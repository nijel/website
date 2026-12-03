from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import skipUnless
from urllib.parse import urljoin

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.utils import timezone
from turbohtml import parse

from posts.models import BlogEntry


@skipUnless(settings.CIHAR_SITE == "website", "Website profile")
@override_settings(ALLOWED_HOSTS=["cihar.com", "cs.cihar.com", "testserver"])
class WebsiteTests(TestCase):
    def test_public_pages(self):
        for path, content in (
            ("/software/", 'href="/software/dofcalc/"'),
            ("/software/dofcalc/", "DOF Calc helps you calculate the depth of field"),
            (
                "/software/codeconv/screenshots/",
                "/media/screenshots/codeconv/small/codeconv.png",
            ),
            ("/publications/", 'href="/publications/debian/01-uvod.html"'),
            ("/publications/debian/01-uvod.html", "Balíčky pro Debian - 1. Úvod"),
            ("/talks/", 'href="/talks/2012/osc-weblate/"'),
            ("/talks/2012/osc-weblate/", "Online translating using Weblate"),
            ("/contact/", 'href="mailto:michal@cihar.com"'),
            ("/donate/", 'href="bitcoin:'),
            ("/donate/thanks/", "Thanks a lot for your donation"),
            ("/search/", "<gcse:search>"),
            ("/.well-known/keybase.txt", "https://keybase.io/nijel"),
        ):
            with self.subTest(path=path):
                self.assertContains(self.client.get(path), content)

    def test_software_source_links(self):
        response = self.client.get("/software/dofcalc/")
        repository = "https://github.com/nijel/dof-calc"
        self.assertContains(response, f"git clone {repository}.git")
        self.assertContains(response, f'href="{repository}"')
        self.assertContains(response, f'href="{repository}/issues"')
        self.assertNotContains(response, "openhub.net")

    def test_software_maintenance_notices(self):
        generic = "This software is no longer maintained."
        for slug, message, link in (
            ("winexit", generic, "/contact/"),
            ("codeconv", generic, "/contact/"),
            ("dofcalc", generic, None),
            ("gepes", generic, None),
            ("photo-uploader", generic, None),
            ("ukolovnik", generic, None),
            ("imap-utils", generic, None),
            ("polld", generic, None),
            ("wessie", generic, None),
            ("filebrowser", generic, None),
            ("odorik", "My Odorik tools are no longer maintained.", None),
            (
                "slovnik",
                "My StarDict dictionary scripts are no longer maintained.",
                None,
            ),
            ("diva", "These scripts are no longer maintained.", None),
            ("hotsanic", "These modules are no longer maintained.", None),
            ("alcasync", generic, "https://wammu.eu/gammu/"),
            ("kalcatel", generic, "https://wammu.eu/wammu/"),
        ):
            with self.subTest(slug=slug):
                response = self.client.get(f"/software/{slug}/")
                self.assertContains(response, message, count=1)
                page = parse(response.content.decode())
                self.assertEqual(len(page.select("main p.notice")), 1)
                self.assertEqual(len(page.select("main h2 + p.notice")), 1)
                self.assertFalse(page.select("main p.warning"))
                links = page.select("main p.notice a")
                self.assertEqual(
                    [anchor.attrs["href"] for anchor in links], [link] if link else []
                )

    def test_czech_software_maintenance_notice(self):
        response = self.client.get(
            "/software/winexit/", headers={"host": "cs.cihar.com"}
        )
        self.assertContains(response, "Tento software se už neudržuje.")
        self.assertContains(response, '<a href="/contact/">ozvěte se mi</a>', html=True)

    def test_enca_uses_new_upstream(self):
        response = self.client.get("/software/enca/")
        upstream = "https://github.com/Project-OSS-Revival/enca"
        self.assertContains(
            response,
            f'<p class="notice">Enca is now maintained by <a href="{upstream}">'
            "Project-OSS-Revival</a>.</p>",
            html=True,
        )
        self.assertContains(response, f"git clone {upstream}.git")
        for path in ("", "/issues", "/releases"):
            self.assertContains(response, f'href="{upstream}{path}"')
        self.assertContains(response, "Historical downloads (version 1.19)")
        self.assertContains(
            response, 'href="https://dl.cihar.com/enca/enca-1.19.tar.xz"'
        )
        self.assertNotContains(response, "github.com/nijel/enca")

    def test_retired_services_keep_their_pages(self):
        for slug, notice, old_host in (
            ("ntp", "The NTP server has shut down.", "ntp.cihar.com"),
            ("jabber", "The Jabber server has shut down.", "jabber.cihar.com"),
            (
                "bitcoin",
                "The Bitcoin and Litecoin nodes and ElectrumX servers have shut down.",
                "btc.cihar.com",
            ),
        ):
            with self.subTest(slug=slug):
                response = self.client.get(f"/software/{slug}/")
                self.assertContains(
                    response, f'<p class="notice">{notice}</p>', html=True
                )
                self.assertNotContains(response, old_host)
                if slug == "bitcoin":
                    self.assertContains(
                        response, "running-bitcoin-node-and-electrumx-server/"
                    )
                    self.assertNotContains(response, 'id="faq"')

    def test_software_index_shows_wammu_and_bitcoin_status(self):
        response = self.client.get("/software/")
        self.assertContains(
            response, "<strong>No longer maintained.</strong>", html=True
        )
        self.assertContains(
            response, "I used to run Bitcoin and Litecoin nodes and ElectrumX servers."
        )
        self.assertContains(response, '<a class="smallshot" href="/software/bitcoin/">')
        self.assertNotContains(response, "btc.cihar.com")

    def test_czech_license(self):
        response = self.client.get("/license/", headers={"host": "cs.cihar.com"})
        self.assertContains(response, "Licence obsahu")
        self.assertContains(response, "Licence softwaru")
        self.assertContains(response, "Kód napsaný pro tyto weby")
        self.assertContains(response, "AGPL-3.0-only")
        self.assertContains(response, "Zdrojový kód")

    def test_czech_project_sidebar(self):
        response = self.client.get("/license/", headers={"host": "cs.cihar.com"})
        self.assertContains(response, ">Moje projekty</div>")
        self.assertContains(
            response,
            '<p>Založil jsem <a href="https://weblate.org/">Weblate</a>, '
            "otevřený nástroj pro překlad softwaru.</p>",
            html=True,
        )
        self.assertContains(
            response,
            '<p>Ubytujte se u nás v <a href="https://apartmancvikov.cz/">'
            "Apartmánu Cvikov</a> v Lužických horách.</p>",
            html=True,
        )

    def test_czech_follow_links(self):
        response = self.client.get("/license/", headers={"host": "cs.cihar.com"})
        self.assertContains(response, "Sledujte mě")
        for label in (
            "Weblate na Mastodonu",
            "Weblate na LinkedInu",
            "Weblate na Bluesky",
            "Weblate na X",
            "Weblate na GitHubu",
        ):
            with self.subTest(label=label):
                self.assertContains(response, f">{label}</a>")

    def test_software_page_omits_project_donation_section(self):
        for host, heading in (
            ("cihar.com", "Support this project"),
            ("cs.cihar.com", "Podpořte tento projekt"),
        ):
            with self.subTest(host=host):
                response = self.client.get("/software/dofcalc/", headers={"host": host})
                self.assertNotContains(response, heading)

    def test_screenshot_gallery_loads_lightbox_scripts_only_on_gallery(self):
        gallery = self.client.get("/software/codeconv/screenshots/")
        software = self.client.get("/software/codeconv/")
        for script in (
            "jquery-1.4.3.min.js",
            "jquery.color.min.js",
            "jquery.lightbox.min.js",
        ):
            markup = f'<script src="/media/js/{script}"></script>'
            self.assertContains(gallery, markup, html=True)
            self.assertNotContains(software, markup, html=True)
        self.assertContains(gallery, 'href="/media/screenshots/codeconv/codeconv.png"')

    def test_legacy_redirects(self):
        for path, destination in (
            ("/software/ukolovnik/demo/", "/software/ukolovnik/"),
            ("/slovnik-debian/", "/software/slovnik/"),
            ("/thing/legacy/", "/donate/"),
        ):
            with self.subTest(path=path):
                self.assertRedirects(self.client.get(path), destination)

    def test_migrated_nginx_redirects_are_permanent(self):
        for path, destination in (
            ("/index.php", "/"),
            ("/gammu/report/index.php", "/gammu/report/"),
            ("/gammu/report/old", "https://wammu.eu/support/bugs/"),
            ("/gammu/python/old", "https://wammu.eu/python-gammu/"),
            ("/gammu/support/old", "https://wammu.eu/support/"),
            ("/gammu/phonedb/history.png", "https://wammu.eu/phones/history.png"),
            ("/gammu/gammu.xml", "https://wammu.eu/api/pad/gammu.xml"),
            ("/api/pad/gammu.xml", "https://wammu.eu/api/pad/gammu.xml"),
            ("/gammu/gammu.doap", "https://wammu.eu/api/doap/gammu.xml"),
            ("/gammu/api/old", "https://wammu.eu/docs/manual/c/"),
            ("/gammu/gammu.1.html", "https://wammu.eu/docs/manual/gammu/index.html"),
            ("/gammu/old", "https://wammu.eu/gammu/"),
            ("/wammu/old", "https://wammu.eu/wammu/"),
            ("/phpMyAdmin/old", "https://cihar.com/software/phpmyadmin/"),
            ("/misc/win/codeconv/", "https://cihar.com/software/codeconv/"),
            ("/codeconv-source/", "https://cihar.com/software/codeconv/"),
            ("/misc/win/codeconv/old.exe", "https://dl.cihar.com/codeconv/old.exe"),
            ("/misc/old", "https://cihar.com/software/"),
            ("/patches/old", "https://cihar.com/software/"),
            ("/debian/old", "https://cihar.com/software/debian/"),
            ("/packtest/old", "https://packtest.cihar.com/"),
            ("/alcatel/main.php", "https://cihar.com/publications/misc/"),
            ("/alcatel/main.php/page6.en.html", "https://cihar.com/software/alcasync/"),
            (
                "/alcatel/main.php/page6.cs.html",
                "https://cs.cihar.com/software/alcasync/",
            ),
            ("/alcatel/page7.en.html", "https://cihar.com/software/kalcatel/"),
            ("/alcatel/page7.cs.html", "https://cs.cihar.com/software/kalcatel/"),
            ("/alcatel/old", "https://cihar.com/software/kalcatel/"),
            ("/diva/old", "https://cihar.com/software/diva/"),
            ("/photos/old", "https://photos.cihar.com/"),
            ("/ads/old", "https://cihar.com/donate/"),
            (
                "/software/winexit/WinExit.zip",
                "https://dl.cihar.com/misc/win/WinExit.zip",
            ),
            ("/software/slovnik/stardict-1.png", "https://cihar.com/software/slovnik/"),
        ):
            with self.subTest(path=path):
                response = self.client.get(f"{path}?ref=a%26b&ref=c")
                self.assertEqual(response.status_code, 301)
                self.assertEqual(response["Location"], f"{destination}?ref=a%26b&ref=c")

    def test_legacy_redirect_encodes_path_and_keeps_index_redirect_on_site(self):
        response = self.client.get("/gammu/phonedb/a%3Fb%23c/%C4%8D.png?view=full")
        self.assertEqual(
            response["Location"],
            "https://wammu.eu/phones/a%3Fb%23c/%C4%8D.png?view=full",
        )
        response = self.client.get("/%2Foutside.example/index.php")
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response["Location"], "/%2Foutside.example/")

    def test_retired_aktivity_url_returns_not_found(self):
        self.assertEqual(self.client.get("/aktivity/old").status_code, 404)

    def test_legacy_documentation_redirects(self):
        for path, target in (
            ("/software/enca/doc", "https://ossrevival.org/enca/"),
            ("/software/enca/doc/", "https://ossrevival.org/enca/"),
            (
                "/software/enca/doc/libenca-Analyser.html",
                "https://ossrevival.org/enca/libenca-Analyser.html",
            ),
            ("/software/photo-uploader/doc", "/software/photo-uploader/"),
            ("/software/photo-uploader/doc/", "/software/photo-uploader/"),
            (
                "/software/photo-uploader/doc/man/index.html",
                "/software/photo-uploader/",
            ),
        ):
            with self.subTest(path=path):
                response = self.client.get(f"{path}?source=legacy%20link")
                self.assertEqual(response.status_code, 301)
                self.assertEqual(response["Location"], f"{target}?source=legacy%20link")

    def test_legacy_index_and_publications_redirects_keep_website_hostname(self):
        for host in ("cihar.com", "cs.cihar.com"):
            for path, target, status in (
                ("/index.html", "/", 302),
                ("/publications/publications", "/publications/", 301),
                ("/publications/publications/", "/publications/", 301),
                (
                    "/publications/publications/debian/01-uvod.html",
                    "/publications/debian/01-uvod.html",
                    301,
                ),
            ):
                with self.subTest(host=host, path=path):
                    response = self.client.get(
                        f"{path}?ref=archive", secure=True, headers={"host": host}
                    )
                    self.assertEqual(response.status_code, status)
                    self.assertEqual(
                        urljoin(f"https://{host}{path}", response["Location"]),
                        f"https://{host}{target}?ref=archive",
                    )

    def test_legacy_public_key_files_keep_their_root_urls_and_bytes(self):
        static_root = settings.BASE_DIR / "website/static/website"
        for filename, content_type in (
            ("gpg-migration-2009.txt", "text/plain; charset=utf-8"),
            ("michal-cihar.gpg", "application/octet-stream"),
            ("michal-cihar.id_ed25519.pub", "application/octet-stream"),
            ("michal-cihar.id_rsa.pub", "application/octet-stream"),
        ):
            for host in ("cihar.com", "cs.cihar.com"):
                with self.subTest(host=host, filename=filename):
                    response = self.client.get(f"/{filename}", headers={"host": host})
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response["Content-Type"], content_type)
                    self.assertEqual(
                        b"".join(response.streaming_content),
                        (static_root / filename).read_bytes(),
                    )

    def test_software_documentation_updates_in_both_languages(self):
        for host, documentation, usage in (
            ("cihar.com", "The API documentation is available", "For basic uploading"),
            ("cs.cihar.com", "API dokumentace je dostupná", "Pro nahrání fotek"),
        ):
            with self.subTest(host=host):
                enca = self.client.get("/software/enca/", headers={"host": host})
                self.assertContains(enca, documentation)
                self.assertContains(enca, 'href="https://ossrevival.org/enca/"')
                photo_uploader = self.client.get(
                    "/software/photo-uploader/", headers={"host": host}
                )
                self.assertContains(photo_uploader, usage)
                self.assertContains(photo_uploader, "photo-upload -s ")
                self.assertNotContains(photo_uploader, "/software/photo-uploader/doc/")

    def test_host_selects_language_and_translation_link(self):
        path = "/contact/?source=test&view=full"
        czech = self.client.get(path, headers={"host": "cs.cihar.com"})
        self.assertContains(czech, '<html lang="cs">')
        self.assertContains(
            czech,
            '<a class="skip-link" href="#main-content">Přejít na hlavní obsah</a>',
            html=True,
        )
        self.assertContains(
            czech, '<a href="https://cs.cihar.com/software/">Programy</a>', html=True
        )
        self.assertContains(
            czech,
            '<a href="https://cihar.com/contact/?source=test&amp;view=full">English</a>',
            html=True,
        )
        english = self.client.get(path, headers={"host": "cihar.com"})
        self.assertContains(english, '<html lang="en">')
        self.assertContains(
            english, '<a href="https://cihar.com/software/">Software</a>', html=True
        )
        self.assertContains(
            english,
            '<a href="https://cs.cihar.com/contact/?source=test&amp;view=full">Česky</a>',
            html=True,
        )

    @override_settings(BLOG_ORIGIN="https://blog.example.test")
    def test_home_and_debian_embed_published_posts(self):
        author = get_user_model().objects.create_user("sample-author")
        dated = datetime(2020, 7, 1, 22, 30, tzinfo=UTC)
        published = BlogEntry.objects.create(
            author=author,
            title="Published Debian example",
            slug="published-debian",
            date=dated,
            body="Published post body",
        )
        published.tags.add("Debian")
        other = BlogEntry.objects.create(
            author=author,
            title="Other published example",
            slug="other-published",
            date=dated - timedelta(days=1),
            body="Other post body",
        )
        scheduled = BlogEntry.objects.create(
            author=author,
            title="Scheduled Debian example",
            slug="scheduled-debian",
            date=timezone.now() + timedelta(days=2),
            body="Scheduled post body",
        )
        scheduled.tags.add("Debian")
        url = "https://blog.example.test/archives/2020/07/02/published-debian/?utm_source=cihar.com"

        home = self.client.get("/")
        self.assertContains(home, f'<a href="{url}">{published.title}</a>', html=True)
        self.assertContains(home, other.title)
        self.assertNotContains(home, scheduled.title)

        debian = self.client.get("/software/debian/")
        self.assertContains(
            debian,
            f'<a href="{url}&amp;utm_term=debian">{published.title}</a>',
            html=True,
        )
        self.assertNotContains(debian, other.title)
        self.assertNotContains(debian, scheduled.title)

    def test_debian_repository_lists_packages_and_sources(self):
        downloads = Path(self.enterContext(TemporaryDirectory()))
        repository = downloads / "debian"
        section = repository / "dists/sid/main"
        pool = "pool/main/e/example"
        for architecture in ("i386", "amd64"):
            package = f"example_1.2-3_{architecture}.deb"
            index = section / f"binary-{architecture}/Packages"
            index.parent.mkdir(parents=True)
            index.write_text(
                f"Package: example\nVersion: 1.2-3\nArchitecture: {architecture}\n"
                f"Filename: {pool}/{package}\nDescription: Synthetic package\n"
                " Additional description\n",
                encoding="utf-8",
            )
            binary = repository / pool / package
            binary.parent.mkdir(parents=True, exist_ok=True)
            binary.write_bytes(bytes(2048))

        sources = section / "source/Sources"
        sources.parent.mkdir()
        sources.write_text(
            "Package: example\nVersion: 1.2-3\n"
            f"Directory: {pool}\n"
            "Files:\n"
            " 00000000000000000000000000000000 10 example_1.2-3.dsc\n"
            " 00000000000000000000000000000000 20 example_1.2.orig.tar.xz\n",
            encoding="utf-8",
        )
        for name in ("contrib", "non-free"):
            for relative_path in (
                "binary-i386/Packages",
                "binary-amd64/Packages",
                "source/Sources",
            ):
                index = section.parent / name / relative_path
                index.parent.mkdir(parents=True)
                index.touch()

        with self.settings(FILES_PATH=downloads, DEBIAN_REPO_PATH=repository):
            response = self.client.get("/software/debian/")
        for content in (
            "<td>example</td>",
            "<td>1.2-3</td>",
            "Synthetic package",
            f'<a href="https://debian.cihar.com/{pool}/example_1.2-3_i386.deb">example_1.2-3_i386.deb (2.0 KiB)</a>',
            f'href="https://debian.cihar.com/{pool}/example_1.2-3_amd64.deb"',
            f'href="https://debian.cihar.com/{pool}/example_1.2-3.dsc"',
            f'href="https://debian.cihar.com/{pool}/example_1.2.orig.tar.xz"',
        ):
            with self.subTest(content=content):
                self.assertContains(response, content)

    def test_debian_page_renders_without_repository_indexes(self):
        empty_root = Path(self.enterContext(TemporaryDirectory()))
        with self.settings(FILES_PATH=empty_root, DEBIAN_REPO_PATH=empty_root):
            response = self.client.get("/software/debian/")
        self.assertContains(response, "<h3>Binary Packages Listing</h3>")
        self.assertContains(response, "<h3>Source Packages Listing</h3>")
        self.assertNotContains(response, "Section main")
