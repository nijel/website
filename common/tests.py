from pathlib import Path
from tempfile import TemporaryDirectory

from django.conf import settings
from django.templatetags.static import static
from django.test import SimpleTestCase
from turbohtml import parse


class SiteTests(SimpleTestCase):
    def test_health(self):
        response = self.client.get("/healthz")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"ok\n")
        self.assertEqual(response.headers["Content-Type"], "text/plain")
        self.assertIn("no-store", response.headers["Cache-Control"])

    def test_health_over_http_with_https_redirect_enabled(self):
        with self.settings(SECURE_SSL_REDIRECT=True, ALLOWED_HOSTS=["127.0.0.1"]):
            response = self.client.get("/healthz", headers={"host": "127.0.0.1:8000"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"ok\n")

    def test_license(self):
        response = self.client.get("/license/")
        self.assertContains(response, "CC BY-SA 3.0")
        self.assertContains(response, "AGPL-3.0-only")
        self.assertContains(
            response, 'href="https://www.gnu.org/licenses/agpl-3.0.html"'
        )
        self.assertContains(response, 'href="https://github.com/nijel/website"')
        self.assertContains(
            response, 'href="https://github.com/nijel/website/releases"'
        )
        self.assertNotContains(response, "Engine License")

    def test_responsive_layout(self):
        response = self.client.get("/license/")
        self.assertContains(
            response,
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
            html=True,
        )
        self.assertContains(
            response,
            '<a class="skip-link" href="#main-content">Skip to main content</a>',
            html=True,
        )
        self.assertContains(
            response, '<main class="content" id="main-content" tabindex="-1">'
        )

    def test_source_sans_assets(self):
        stylesheet = static("weblate_fonts/source-sans-3.css")
        font = static("weblate_fonts/source-sans/woff2/SourceSans3-Regular.ttf.woff2")
        self.assertContains(
            self.client.get("/license/"),
            f'<link rel="stylesheet" href="{stylesheet}">',
            html=True,
        )
        response = self.client.get(stylesheet)
        self.assertEqual(response.status_code, 200)
        self.assertIn(
            font.rsplit("/", 1)[-1].encode(), b"".join(response.streaming_content)
        )
        self.assertEqual(self.client.head(font).status_code, 200)

    def test_site_stylesheet_uses_content_hashed_url(self):
        stylesheet = static("common/style.css")
        self.assertRegex(stylesheet, r"^/static/common/style\.[0-9a-f]{12}\.css$")
        self.assertContains(
            self.client.get("/license/"),
            f'<link rel="stylesheet" type="text/css" href="{stylesheet}">',
            html=True,
        )
        response = self.client.head(stylesheet)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["Content-Type"], "text/css")

    def test_retired_search_redirects_to_home(self):
        for path in ("/search/", "/search", "/search/?q=example"):
            with self.subTest(path=path):
                self.assertRedirects(
                    self.client.get(path),
                    "/",
                    status_code=301,
                    fetch_redirect_response=False,
                )
        self.assertNotContains(self.client.get("/license/"), 'href="/search/"')

    def test_stay_box_precedes_follow_box(self):
        response = self.client.get("/license/")
        self.assertContains(
            response,
            '<div class="boxtitle" id="sidebar-stay-title">Stay with us</div>',
            html=True,
        )
        self.assertContains(
            response, '<h2 id="follow-personal-title">Follow me</h2>', html=True
        )
        self.assertContains(
            response,
            '<p><a href="https://apartmancvikov.cz/">'
            "Apartmán Cvikov</a> in the Lusatian Mountains.</p>",
            html=True,
        )
        sidebar = parse(response.content.decode())
        stay_box = '.sidebar [aria-labelledby="sidebar-stay-title"]'
        links = sidebar.select(f"{stay_box} a")
        self.assertEqual(
            [link.attrs["href"] for link in links],
            ["https://apartmancvikov.cz/"],
        )
        self.assertTrue(
            sidebar.select(f'{stay_box} + [aria-labelledby="follow-personal-title"]')
        )

    def test_follow_links(self):
        response = self.client.get("/license/")
        self.assertContains(
            response,
            '<h2 id="follow-weblate-title">Follow <a href="https://weblate.org/">'
            "Weblate</a></h2>",
            html=True,
        )
        sidebar = parse(response.content.decode())
        for title, urls in (
            (
                "follow-personal-title",
                [
                    "https://mastodon.social/@nijel",
                    "https://www.linkedin.com/in/nijel",
                    "https://bsky.app/profile/cihar.com",
                    "https://x.com/mcihar",
                    "https://github.com/nijel",
                ],
            ),
            (
                "follow-weblate-title",
                [
                    "https://weblate.org/",
                    "https://fosstodon.org/@weblate",
                    "https://www.linkedin.com/company/weblate",
                    "https://bsky.app/profile/weblate.org",
                    "https://x.com/WeblateOrg",
                    "https://github.com/WeblateOrg",
                ],
            ),
            (
                "sidebar-blog-title",
                [
                    "https://blog.cihar.com/",
                    "https://blog.cihar.com/rss.xml",
                    "https://blog.cihar.com/atom.xml",
                ],
            ),
        ):
            with self.subTest(title=title):
                links = sidebar.select(f'.sidebar [aria-labelledby="{title}"] a')
                self.assertEqual([link.attrs["href"] for link in links], urls)

    def test_site_metadata(self):
        robots = self.client.get("/robots.txt")
        self.assertEqual(robots.status_code, 200)
        self.assertEqual(robots.headers["Content-Type"], "text/plain")
        self.assertTrue(b"".join(robots.streaming_content))
        icon = self.client.get("/favicon.ico")
        self.assertEqual(icon.status_code, 200)
        self.assertTrue(
            b"".join(icon.streaming_content).startswith(b"\x00\x00\x01\x00")
        )

    def test_legacy_site_metadata_keeps_its_cache_headers(self):
        for path in ("/favicon.ico", "/robots.txt"):
            with self.subTest(path=path):
                response = self.client.head(path)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response["Cache-Control"], "max-age=2592000")
                self.assertTrue(response.has_header("Expires"))

    def test_touch_icons_use_static_urls(self):
        response = self.client.get("/license/")
        self.assertContains(
            response,
            '<link rel="icon" href="/favicon.ico" type="image/x-icon">',
            html=True,
        )
        for filename in (
            "touch-icon-iphone.png",
            "touch-icon-ipad.png",
            "touch-icon-iphone-retina.png",
            "touch-icon-ipad-retina.png",
        ):
            with self.subTest(filename=filename):
                path = static(f"common/{filename}")
                self.assertContains(response, f'href="{path}"')
                self.assertEqual(self.client.head(path).status_code, 200)
                self.assertEqual(
                    self.client.head(f"/media/{filename}").status_code, 404
                )

    def test_missing_page_uses_site_error_template(self):
        response = self.client.get("/missing-example/")
        self.assertContains(response, "<h2>Page Not Found</h2>", status_code=404)
        self.assertContains(
            response, '<a href="/">Go to the home page</a>', status_code=404, html=True
        )
        self.assertNotContains(response, 'href="/search/"', status_code=404)
        self.assertTemplateUsed(response, "common/404.html")
        self.assertTemplateUsed(response, f"{settings.CIHAR_SITE}/base.html")

    def test_deployment_media_is_served_by_blog_profile(self):
        media_root = Path(self.enterContext(TemporaryDirectory()))
        content = b"Synthetic deployment media\n"
        (media_root / "deployment-example.txt").write_bytes(content)
        (media_root / ".hidden.txt").write_bytes(content)
        with self.settings(MEDIA_ROOT=media_root):
            response = self.client.get("/media/deployment-example.txt")
            self.assertEqual(self.client.get("/media/.hidden.txt").status_code, 404)
        if settings.CIHAR_SITE == "blog":
            self.assertContains(response, content)
        else:
            self.assertEqual(response.status_code, 404)
