from datetime import UTC, datetime, timedelta
from unittest import skipUnless
from urllib.parse import urljoin

from django.conf import settings
from django.contrib.auth import get_user_model
from django.templatetags.static import static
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
                static("website/screenshots/codeconv/small/codeconv.png"),
            ),
            ("/publications/", 'href="/publications/debian/01-uvod.html"'),
            ("/publications/debian/01-uvod.html", "Balíčky pro Debian - 1. Úvod"),
            (
                "/publications/linuxsoft/phpmyadmin-1-instalace.html",
                static("website/publications/linuxsoft/login.png"),
            ),
            ("/talks/", 'href="/talks/2012/osc-weblate/"'),
            ("/talks/2012/osc-weblate/", "Online translating using Weblate"),
            ("/contact/", 'href="mailto:michal@cihar.com"'),
            ("/donate/", 'href="bitcoin:'),
            ("/donate/thanks/", "Thanks a lot for your donation"),
            ("/.well-known/keybase.txt", "https://keybase.io/nijel"),
        ):
            with self.subTest(path=path):
                self.assertContains(self.client.get(path), content)

    def test_homepage_bio(self):
        for host, language, location, description, past_work in (
            (
                "cihar.com",
                "en",
                '<a href="https://www.cvikov.cz/">Cvikov</a>, Czechia.',
                "is a free and open source platform for continuous localization.",
                'I previously maintained packages for <a href="https://www.debian.org/">'
                'Debian</a> and contributed to <a href="https://www.phpmyadmin.net/">'
                "phpMyAdmin</a> for 18 years.",
            ),
            (
                "cs.cihar.com",
                "cs",
                'žiji ve <a href="https://www.cvikov.cz/">Cvikově</a>.',
                "je svobodná platforma pro průběžnou lokalizaci.",
                'Dříve jsem spravoval balíčky pro <a href="https://www.debian.org/">'
                'Debian</a> a 18 let jsem přispíval do <a href="https://www.phpmyadmin.net/">'
                "phpMyAdminu</a>.",
            ),
        ):
            with self.subTest(host=host):
                response = self.client.get("/", headers={"host": host})
                self.assertContains(response, location)
                self.assertContains(
                    response,
                    f'<a href="https://weblate.org/{language}/features/">Weblate</a> '
                    f"{description}",
                )
                self.assertContains(response, past_work)

    def test_software_source_links(self):
        response = self.client.get("/software/dofcalc/")
        repository = "https://github.com/nijel/dof-calc"
        self.assertContains(response, f"git clone {repository}.git")
        self.assertContains(response, f'href="{repository}"')
        self.assertContains(response, f'href="{repository}/issues"')
        self.assertNotContains(response, "openhub.net")

    def test_imap_utils_links_to_archived_issues(self):
        issues = "https://github.com/nijel/imap-utils/issues"
        for host, message in (
            (
                "cihar.com",
                f'Browse the <a href="{issues}">archived issues on GitHub</a>.',
            ),
            (
                "cs.cihar.com",
                f'Prohlédněte si <a href="{issues}">archiv hlášení na GitHubu</a>.',
            ),
        ):
            with self.subTest(host=host):
                response = self.client.get(
                    "/software/imap-utils/", headers={"host": host}
                )
                self.assertContains(response, f"<p>{message}</p>", count=1, html=True)

    def test_contact_page_shows_email_pgp_and_follow_links(self):
        for host, personal_heading, follow in (
            ("cihar.com", "Follow me", "Follow"),
            ("cs.cihar.com", "Sledujte mě", "Sledujte"),
        ):
            with self.subTest(host=host):
                response = self.client.get("/contact/", headers={"host": host})
                license_page = self.client.get("/license/", headers={"host": host})
                self.assertNotContains(response, "xmpp:")
                self.assertNotContains(response, "FreeNode")
                self.assertNotContains(response, "PostalAddress")
                contact = parse(response.content.decode())
                reference = parse(license_page.content.decode())
                for group, heading in (
                    ("personal", personal_heading),
                    ("weblate", f'{follow} <a href="https://weblate.org/">Weblate</a>'),
                ):
                    title_id = f"follow-{group}-title"
                    self.assertContains(
                        response,
                        f'<h2 id="{title_id}">{heading}</h2>',
                        count=1,
                        html=True,
                    )
                    selector = f'[aria-labelledby="{title_id}"] li a'
                    links = contact.select(f"main {selector}")
                    sidebar_links = reference.select(f".sidebar {selector}")
                    self.assertEqual(len(links), 5)
                    self.assertEqual(
                        [link.attrs["href"] for link in links],
                        [link.attrs["href"] for link in sidebar_links],
                    )
                self.assertEqual(
                    [link.attrs["href"] for link in contact.select("main > p a")],
                    ["mailto:michal@cihar.com", static("website/michal-cihar.asc")],
                )
                self.assertFalse(
                    contact.select(".sidebar .follow-profile, #sidebar-blog-title")
                )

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

    def test_debian_page_describes_past_contributions(self):
        response = self.client.get("/software/debian/")
        self.assertContains(response, "I am no longer involved with the project.")
        self.assertContains(
            response,
            '<a href="/publications/debian/">My articles about packaging for Debian</a>',
            html=True,
        )
        for obsolete in ("launchpad.net/~nijel", "qa.debian.org", "apt-key", "deb-src"):
            self.assertNotContains(response, obsolete)

        czech = self.client.get("/software/debian/", headers={"host": "cs.cihar.com"})
        self.assertContains(czech, "Dnes se už na projektu nepodílím.")
        self.assertContains(
            self.client.get("/software/"), "I used to contribute to Debian."
        )

    def test_updated_software_links(self):
        index = self.client.get("/software/")
        self.assertContains(
            index,
            '<p><strong>News:</strong> <a href="https://www.phpmyadmin.net/news/">'
            "https://www.phpmyadmin.net/news/</a></p>",
            html=True,
        )
        self.assertNotContains(index, "planet.phpmyadmin.net")

        for slug, filename in (
            ("dofcalc", "dofcalc/dofcalc-0.1.1.tar.gz"),
            ("gepes", "gepes/gepes-0.3.0.tar.gz"),
        ):
            with self.subTest(slug=slug):
                response = self.client.get(f"/software/{slug}/")
                self.assertNotContains(response, "store.ovi.com")
                self.assertContains(response, f'href="https://dl.cihar.com/{filename}"')

        uploader = self.client.get("/software/photo-uploader/")
        self.assertNotContains(uploader, "sberna.")
        for lab in ("ilikePHOTO", "FotoStar"):
            self.assertContains(uploader, f"<li>{lab}</li>", html=True)

        dictionaries = self.client.get("/software/slovnik/")
        self.assertContains(
            dictionaries, 'href="https://build.opensuse.org/project/show/Education"'
        )
        self.assertContains(dictionaries, 'href="https://dl.cihar.com/slovnik/stable/"')
        self.assertNotContains(dictionaries, 'href="/software/debian/"')

    def test_homepage_links_to_donations_only_in_footer(self):
        for host in ("cihar.com", "cs.cihar.com"):
            with self.subTest(host=host):
                response = self.client.get("/", headers={"host": host})
                self.assertContains(
                    response, 'href="https://apartmancvikov.cz/"', count=1
                )
                document = parse(response.content.decode())
                links = document.select('a[href$="/donate"], a[href$="/donate/"]')
                self.assertEqual(len(links), 1)
                self.assertEqual(
                    len(document.select('footer a[href="https://cihar.com/donate/"]')),
                    1,
                )

    def test_donation_links_in_both_languages(self):
        for host, weblate_label in (
            ("cihar.com", "Weblate donation page"),
            ("cs.cihar.com", "stránku s příspěvky pro Weblate"),
        ):
            with self.subTest(host=host):
                donation = self.client.get("/donate/", headers={"host": host})
                for url in (
                    "https://github.com/sponsors/nijel",
                    "https://liberapay.com/nijel/",
                    "https://bitcoin.org/en/",
                    "bitcoin:3Q1y5jdRKWFerTSCRdFe4EjSE7TUukSxLg",
                    "litecoin:MVMVS5nU3uHxRiRnd5vbKqt4zEcaenyEpm",
                ):
                    self.assertContains(donation, f'href="{url}"')
                self.assertContains(
                    donation,
                    f'<a href="https://weblate.org/donate/">{weblate_label}</a>',
                    html=True,
                )
                self.assertNotContains(
                    donation, "bitcoin:MVMVS5nU3uHxRiRnd5vbKqt4zEcaenyEpm"
                )
                self.assertNotContains(donation, "paypal.com")
                self.assertNotContains(donation, "PayPal")
                self.assertNotContains(donation, "www.bitcoin.org/")

    def test_publications_links_in_both_languages(self):
        for host in ("cihar.com", "cs.cihar.com"):
            with self.subTest(host=host):
                publications = self.client.get("/publications/", headers={"host": host})
                self.assertContains(publications, "Linuxsoft.cz.", count=2)
                self.assertContains(
                    publications,
                    'href="/publications/linuxsoft/phpmyadmin-1-instalace.html"',
                )
                self.assertNotContains(publications, "linuxsoft.cz/article_list.php")
                self.assertNotContains(publications, "linuxsoft.cz/user_page.php")
                self.assertNotContains(publications, "phpmyadmin.cz")

    def test_historical_references_use_working_links_or_plain_text(self):
        for path, removed, expected in (
            (
                "/publications/debian/07-postinst.html",
                ("women.debian.org/wiki/English/MaintainerScripts",),
                (
                    "debian-policy/ch-maintainerscripts.html#summary-of-ways-maintainer-scripts-are-called",
                ),
            ),
            (
                "/publications/debian/11-distribuce.html",
                ("sponsorship_checklist.html",),
                ("kontrolní seznam pro sponzory od Matta Palmera",),
            ),
            (
                "/publications/linuxsoft/lighttpd-lehky-webserver.html",
                ("www.lighttpd.net/download/", "www.lighttpd.net/documentation/"),
                (
                    "download.lighttpd.net/lighttpd/",
                    "redmine.lighttpd.net/projects/1/wiki",
                ),
            ),
            (
                "/publications/linuxsoft/munin-monitorovani-serveru.html",
                ("people.ee.ethz.ch/~oetiker/webtools/rrdtool/", "munin.ping.uio.no"),
                ("github.com/oetiker/rrdtool-1.x", "instalace už není dostupná."),
            ),
            (
                "/publications/misc/phpmyadmin-state-future/",
                ("demo.phpmyadmin.net/master-config/setup/",),
                (
                    "docs.phpmyadmin.net/en/latest/setup.html#using-the-setup-script",
                    "and is no longer available.",
                    static(
                        "website/publications/misc/phpmyadmin/state-future-setup.png"
                    ),
                ),
            ),
            (
                "/talks/2006/linuxalt/",
                ("tuxmobil.org/phones_linux.html",),
                ("<li>TuxMobil</li>",),
            ),
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                for text in removed:
                    self.assertNotContains(response, text)
                for text in expected:
                    self.assertContains(response, text)

    def test_czech_license(self):
        response = self.client.get("/license/", headers={"host": "cs.cihar.com"})
        self.assertContains(response, "Licence obsahu")
        self.assertContains(response, "Licence softwaru")
        self.assertContains(response, "Kód napsaný pro tyto weby")
        self.assertContains(response, "AGPL-3.0-only")
        self.assertContains(response, "Zdrojový kód")

    def test_czech_stay_sidebar(self):
        response = self.client.get("/license/", headers={"host": "cs.cihar.com"})
        self.assertContains(response, ">Ubytujte se u nás</div>")
        self.assertContains(
            response,
            '<p><a href="https://apartmancvikov.cz/">'
            "Apartmán Cvikov</a> v Lužických horách.</p>",
            html=True,
        )

    def test_czech_follow_links(self):
        response = self.client.get("/license/", headers={"host": "cs.cihar.com"})
        for markup in (
            '<h2 id="follow-personal-title">Sledujte mě</h2>',
            '<h2 id="follow-weblate-title">Sledujte <a href="https://weblate.org/">'
            "Weblate</a></h2>",
            '<a href="https://blog.cihar.com/rss.xml">RSS kanál blogu</a>',
            '<a href="https://blog.cihar.com/atom.xml">Atom kanál blogu</a>',
        ):
            self.assertContains(response, markup, html=True)

    def test_software_page_omits_project_donation_section(self):
        for host, heading in (
            ("cihar.com", "Support this project"),
            ("cs.cihar.com", "Podpořte tento projekt"),
        ):
            with self.subTest(host=host):
                response = self.client.get("/software/dofcalc/", headers={"host": host})
                self.assertNotContains(response, heading)

    def test_screenshot_viewer_assets_load_only_on_gallery(self):
        gallery = self.client.get("/software/codeconv/screenshots/")
        software = self.client.get("/software/codeconv/")
        stylesheet = static("website/screenshot-viewer.css")
        script = static("website/js/screenshot-viewer.js")
        for markup in (
            f'<link rel="stylesheet" href="{stylesheet}">',
            f'<script src="{script}" defer></script>',
        ):
            self.assertContains(gallery, markup, html=True)
            self.assertNotContains(software, markup, html=True)
        self.assertNotContains(gallery, "jquery")
        for filename in ("codeconv.png", "codeconv-wine.png"):
            image = static(f"website/screenshots/codeconv/{filename}")
            thumbnail = static(f"website/screenshots/codeconv/small/{filename}")
            self.assertContains(gallery, f'href="{image}"')
            self.assertContains(gallery, f'src="{thumbnail}"')
        self.assertContains(gallery, 'data-screenshot-position="Image 1 of 2"')

    def test_screenshot_viewer_uses_czech_labels(self):
        response = self.client.get(
            "/software/codeconv/screenshots/", headers={"host": "cs.cihar.com"}
        )
        self.assertContains(response, 'aria-label="Prohlížeč snímků obrazovky"')
        self.assertContains(response, 'data-screenshot-position="Obrázek 1 z 2"')
        for label in (
            "Zavřít",
            "Předchozí obrázek",
            "Další obrázek",
            "Otevřít původní obrázek",
        ):
            self.assertContains(response, f">{label}<")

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
            ("/photos/old", "/"),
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
