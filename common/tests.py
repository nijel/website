from datetime import UTC, datetime, timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.utils import timezone

from posts.models import BlogEntry


@override_settings(ALLOWED_HOSTS=["cihar.com", "cs.cihar.com", "blog.cihar.com"])
class SiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        author = get_user_model().objects.create(username="sample-author")
        cls.post = BlogEntry.objects.create(
            author=author,
            title="Published sample",
            slug="published-sample",
            body="Sample post body",
            date=datetime(2020, 7, 1, 22, 30, tzinfo=UTC),
            alternate_slug="alternate-sample",
            image="/old/absolute/path/bitcoin.png",
        )
        cls.post.tags.add("Debian")
        cls.future = BlogEntry.objects.create(
            author=author,
            title="Scheduled sample",
            slug="scheduled-sample",
            alternate_slug="scheduled-alternate",
            body="Sample future post body",
            date=timezone.now() + timedelta(days=2),
        )
        cls.future.tags.add("Debian")

    def get(self, path):
        host = "cihar.com" if settings.CIHAR_SITE == "website" else "blog.cihar.com"
        return self.client.get(path, headers={"host": host})

    def test_home_and_legacy_assets(self):
        self.assertContains(self.get("/"), self.post.title)
        self.assertNotContains(self.get("/"), self.future.title)
        for path in ("/media/style.css", "/favicon.ico", "/robots.txt"):
            with self.subTest(path=path):
                self.assertEqual(self.get(path).status_code, 200)

    def test_website_pages(self):
        if settings.CIHAR_SITE != "website":
            self.skipTest("Website profile")
        self.assertContains(self.get("/software/debian/"), self.post.title)
        self.assertNotContains(self.get("/software/debian/"), self.future.title)
        self.assertEqual(self.get("/software/dofcalc/").status_code, 200)
        self.assertEqual(
            self.get("/software/ukolovnik/demo/")["Location"], "/software/ukolovnik/"
        )
        response = Client().get("/", headers={"host": "cs.cihar.com"})
        self.assertContains(response, '<html lang="cs">')
        self.assertContains(self.get("/"), '<html lang="en">')

    def test_blog_urls(self):
        if settings.CIHAR_SITE != "blog":
            self.skipTest("Blog profile")
        canonical_url = "/archives/2020/07/02/published-sample/"
        self.post.refresh_from_db()
        self.assertEqual(self.post.get_absolute_url(), canonical_url)
        for path in (
            "/archives/2020/07/01/published-sample/",
            "/archives/2020/07/02/alternate-sample/",
        ):
            with self.subTest(path=path):
                self.assertRedirects(
                    self.get(path),
                    canonical_url,
                    status_code=301,
                    fetch_redirect_response=False,
                )
        self.assertContains(self.get(self.post.get_absolute_url()), self.post.title)
        self.assertContains(
            self.get(self.post.get_absolute_url()), "/media/og/bitcoin.png"
        )
        self.assertEqual(self.get("/media/og/bitcoin.png").status_code, 200)
        for path in (
            "/rss.xml",
            "/atom.xml",
            "/archives/debian/",
            "/sitemap-posts.xml",
        ):
            with self.subTest(path=path):
                response = self.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertNotContains(response, self.future.slug)
        self.assertEqual(self.get(self.future.get_absolute_url()).status_code, 404)
        self.assertEqual(
            self.get(
                self.future.get_absolute_url().replace(
                    "scheduled-sample", "scheduled-alternate"
                )
            ).status_code,
            404,
        )
        self.assertEqual(self.get("/sitemap-index.xml").status_code, 200)
        self.assertEqual(self.get("/index.php")["Location"], "/")
