from datetime import UTC, datetime, timedelta
from unittest import skipUnless
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from xml.etree import ElementTree

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.sites.models import Site
from django.templatetags.static import static
from django.test import TestCase
from django.utils import timezone
from posts.models import BlogComment, BlogEntry
from posts.templatetags.gravatar import gravatar_for_email
from turbohtml import parse


@skipUnless(settings.CIHAR_SITE == "blog", "Blog profile")
class BlogTests(TestCase):
    canonical_path = "/archives/2020/07/02/published-sample/"

    @classmethod
    def setUpTestData(cls):
        cls.site, _ = Site.objects.update_or_create(
            pk=settings.SITE_ID, defaults={"domain": "blog.cihar.com", "name": "Blog"}
        )
        Site.objects.clear_cache()
        cls.addClassCleanup(Site.objects.clear_cache)
        cls.author = get_user_model().objects.create_user(
            "sample-author",
            first_name="Sample",
            last_name="Author",
            email="author@example.test",
        )
        cls.post = BlogEntry.objects.create(
            author=cls.author,
            title="Published sample",
            slug="published-sample",
            body="The **published** body",
            date=datetime(2020, 7, 1, 22, 30, tzinfo=UTC),
            alternate_slug="alternate-sample",
            image="/old/absolute/path/bitcoin.png",
        )
        cls.post.tags.add("Debian")
        cls.other = BlogEntry.objects.create(
            author=cls.author,
            title="Other published sample",
            slug="other-sample",
            body="Another published body",
            date=datetime(2020, 6, 1, tzinfo=UTC),
        )
        cls.future = BlogEntry.objects.create(
            author=cls.author,
            title="Scheduled sample",
            slug="scheduled-sample",
            alternate_slug="scheduled-alternate",
            body="Sample future post body",
            date=timezone.now() + timedelta(days=2),
        )
        cls.future.tags.add("Debian")

    def get(self, path):
        return self.client.get(path, secure=True, headers={"host": "blog.cihar.com"})

    def test_home_sidebar_lists_each_project_once(self):
        response = self.get("/")
        self.assertEqual(response.status_code, 200)
        sidebar = parse(response.content.decode()).select(".sidebar")[0]
        links = [link.attrs["href"] for link in sidebar.select("a[href]")]
        for url in ("https://weblate.org/", "https://apartmancvikov.cz/"):
            with self.subTest(url=url):
                self.assertEqual(links.count(url), 1)
        self.assertIn("https://trezor.io?offer_id=12&aff_id=1592", links)

    def test_homepage_links_to_donations_only_in_footer(self):
        response = self.get("/")
        self.assertEqual(response.status_code, 200)
        document = parse(response.content.decode())
        links = document.select('a[href$="/donate"], a[href$="/donate/"]')
        self.assertEqual(len(links), 1)
        self.assertEqual(
            len(document.select('footer a[href="https://cihar.com/donate/"]')), 1
        )

    def test_post_detail_uses_prague_date_and_renders_markup_and_image(self):
        self.post.refresh_from_db()
        self.assertEqual(self.post.get_absolute_url(), self.canonical_path)
        response = self.get(self.canonical_path)
        self.assertContains(
            response, "<p>The <strong>published</strong> body</p>", html=True
        )
        self.assertContains(
            response,
            '<meta property="og:description" content="The published body">',
            html=True,
        )
        self.assertContains(response, 'href="/archives/debian/">Debian</a>')
        image_path = static("blog/og/bitcoin.png")
        self.assertContains(response, f"{settings.BLOG_ORIGIN}{image_path}")
        self.assertEqual(
            self.client.head(image_path).headers["Content-Type"], "image/png"
        )
        self.assertEqual(self.get("/media/og/bitcoin.png").status_code, 404)

    def test_post_detail_preserves_deployment_and_explicit_image_urls(self):
        self.post.image = "/old/absolute/path/deployment image.png"
        self.post.save(update_fields=["image"])
        self.assertContains(
            self.get(self.canonical_path),
            f"{settings.BLOG_ORIGIN}/media/og/deployment%20image.png",
        )
        self.post.image_url = "https://example.test/preview.png"
        self.post.save(update_fields=["image_url"])
        self.assertContains(self.get(self.canonical_path), self.post.image_url)

    def test_planets_omit_retired_phpmyadmin_feed(self):
        response = self.get("/")
        self.assertContains(response, "planet.debian.org")
        self.assertContains(response, "planet.opensuse.org")
        self.assertNotContains(response, "planet.phpmyadmin.net")

    def test_retired_phpmyadmin_redirects_return_not_found(self):
        self.post.tags.add("phpmyadmin")
        for path in ("/pmaredir/", f"/pmaredir/{self.post.slug}/"):
            with self.subTest(path=path):
                self.assertEqual(self.get(path).status_code, 404)
        self.assertContains(self.get("/archives/phpmyadmin/"), self.post.title)

    def test_legacy_post_and_index_redirects(self):
        for path in (
            "/archives/2020/07/01/published-sample/",
            "/archives/2020/07/02/alternate-sample/",
            "/archives/2020/07/02/published-sample-extra/",
        ):
            with self.subTest(path=path):
                self.assertRedirects(
                    self.get(path),
                    self.canonical_path,
                    status_code=301,
                    fetch_redirect_response=False,
                )
        self.assertRedirects(self.get("/index.php"), "/")

    def test_share_links_use_the_canonical_post_url(self):
        title = "Příliš žluťoučký kůň & 100% + # 🦋"
        BlogEntry.objects.filter(pk=self.post.pk).update(title=title)
        origin = "https://blog.example.test"
        post_url = origin + self.canonical_path
        text = f"{title}\n{post_url}"
        with self.settings(BLOG_ORIGIN=origin):
            detail = self.get(self.canonical_path)
            home = self.get("/")

        links = parse(detail.content.decode()).select(".share-links a")
        self.assertEqual(len(links), 5)
        expected = (
            (
                "X",
                "x",
                "twitter.com",
                "/intent/tweet",
                {
                    "url": [post_url],
                    "text": [f"Michal Čihař: {title}"],
                    "via": ["mcihar"],
                },
            ),
            (
                "Facebook",
                "facebook",
                "www.facebook.com",
                "/sharer.php",
                {"u": [post_url]},
            ),
            ("Bluesky", "bluesky", "bsky.app", "/intent/compose", {"text": [text]}),
            ("Mastodon", "mastodon", "share.joinmastodon.org", "/", {"text": [text]}),
            (
                "LinkedIn",
                "linkedin",
                "www.linkedin.com",
                "/sharing/share-offsite/",
                {"url": [post_url]},
            ),
        )
        home_hrefs = {
            link.attrs["href"]
            for link in parse(home.content.decode()).select(".share-links a")
        }
        for link, (platform, icon, host, path, payload) in zip(
            links, expected, strict=True
        ):
            with self.subTest(platform=platform):
                href = link.attrs["href"]
                self.assertIn(href, home_hrefs)
                self.assertEqual(link.attrs["aria-label"], f"Share on {platform}")
                self.assertEqual(
                    link.select("img")[0].attrs["src"], static(f"blog/share/{icon}.svg")
                )
                url = urlsplit(href)
                self.assertEqual(
                    (url.scheme, url.netloc, url.path), ("https", host, path)
                )
                if platform == "Mastodon":
                    self.assertEqual(url.query, "")
                    self.assertEqual(parse_qs(url.fragment), payload)
                else:
                    self.assertEqual(url.fragment, "")
                    self.assertEqual(parse_qs(url.query), payload)

    def test_scheduled_detail_is_visible_only_to_superusers(self):
        path = self.future.get_absolute_url()
        alternate = path.replace("scheduled-sample", "scheduled-alternate")
        for user in (None, self.author):
            if user is not None:
                self.client.force_login(user)
            for url in (path, alternate):
                with self.subTest(user=user, url=url):
                    self.assertContains(
                        self.get(url), "Page Not Found", status_code=404
                    )
        admin = get_user_model().objects.create_superuser("preview-admin")
        self.client.force_login(admin)
        self.assertContains(self.get(path), self.future.body)
        self.assertRedirects(self.get(alternate), path, status_code=301)

    def test_home_and_archives_list_published_posts(self):
        now = datetime(2020, 7, 2, 10, tzinfo=UTC)
        BlogEntry.objects.filter(pk=self.future.pk).update(
            date=now + timedelta(hours=1)
        )
        for path, shows_other in (
            ("/", True),
            ("/archives/", True),
            ("/archives/2020/", True),
            ("/archives/2020/07/", False),
            ("/archives/2020/07/02/", False),
            ("/archives/debian/", False),
        ):
            with (
                self.subTest(path=path),
                patch("django.utils.timezone.now", return_value=now),
            ):
                response = self.get(path)
                self.assertContains(
                    response,
                    f'<a href="{self.canonical_path}">{self.post.title}</a>',
                    html=True,
                )
                self.assertNotContains(response, self.future.title)
                if shows_other:
                    self.assertContains(response, self.other.title)
                else:
                    self.assertNotContains(response, self.other.title)
        self.assertEqual(self.get("/archives/unknown-tag/").status_code, 404)

    def test_tag_pagination_filters_by_language_and_keeps_query(self):
        for index in range(11):
            post = BlogEntry.objects.create(
                author=self.author,
                title=f"Czech archive post {index:02}",
                slug=f"czech-archive-{index:02}",
                body="Czech archive body",
                date=datetime(2020, 5, index + 1, tzinfo=UTC),
                language="cs_CZ",
            )
            post.tags.add("Debian")

        first = self.get("/archives/debian/?lang=cs_CZ")
        self.assertContains(first, "Czech archive post 10")
        self.assertNotContains(first, "Czech archive post 00")
        self.assertNotContains(first, self.post.title)
        self.assertContains(first, 'href="?page=2&amp;lang=cs_CZ"')
        second = self.get("/archives/debian/?page=2&lang=cs_CZ")
        self.assertContains(second, "Czech archive post 00")
        self.assertNotContains(second, "Czech archive post 10")
        self.assertEqual(
            self.get("/archives/debian/?page=3&lang=cs_CZ").status_code, 404
        )

    def test_rss_feeds(self):
        for path, source, version, tagged in (
            ("/rss.xml", "rss2", "2.0", False),
            ("/index.xml", "rss1", "0.91", False),
            ("/archives/debian/index-rss.xml", "rss2", "2.0", True),
            ("/archives/debian/index.xml", "rss2", "0.91", True),
        ):
            with self.subTest(path=path):
                response = self.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.headers["Content-Type"].split(";")[0],
                    "application/rss+xml",
                )
                root = ElementTree.fromstring(response.content)
                self.assertEqual(root.tag, "rss")
                self.assertEqual(root.get("version"), version)
                items = root.findall("./channel/item")
                titles = (
                    [self.post.title] if tagged else [self.post.title, self.other.title]
                )
                self.assertEqual([item.findtext("title") for item in items], titles)
                self.assertEqual(
                    items[0].findtext("link"),
                    f"https://blog.cihar.com{self.canonical_path}?utm_source={source}",
                )
                self.assertIn(
                    "<strong>published</strong>", items[0].findtext("description")
                )

    def test_atom_feeds(self):
        atom = {"a": "http://www.w3.org/2005/Atom"}
        for path, source, tagged in (
            ("/atom.xml", "atom1", False),
            ("/archives/debian/index-atom.xml", "rss2", True),
        ):
            with self.subTest(path=path):
                response = self.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.headers["Content-Type"].split(";")[0],
                    "application/atom+xml",
                )
                root = ElementTree.fromstring(response.content)
                self.assertEqual(root.tag, f"{{{atom['a']}}}feed")
                entries = root.findall("a:entry", atom)
                titles = (
                    [self.post.title] if tagged else [self.post.title, self.other.title]
                )
                self.assertEqual(
                    [entry.findtext("a:title", namespaces=atom) for entry in entries],
                    titles,
                )
                self.assertEqual(
                    entries[0].find("a:link", atom).get("href"),
                    f"https://blog.cihar.com{self.canonical_path}?utm_source={source}",
                )
                self.assertIn(
                    "<strong>published</strong>",
                    entries[0].findtext("a:summary", namespaces=atom),
                )

    def test_sitemaps_publish_canonical_urls(self):
        namespace = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        for path, root_tag, element, urls in (
            (
                "/sitemap.xml",
                "sitemapindex",
                "sitemap",
                {
                    "/sitemap-posts.xml",
                    "/sitemap-pages.xml",
                    "/sitemap-index.xml",
                },
            ),
            (
                "/sitemap-posts.xml",
                "urlset",
                "url",
                {
                    self.canonical_path,
                    self.other.get_absolute_url(),
                },
            ),
            ("/sitemap-pages.xml", "urlset", "url", {"/license/"}),
            ("/sitemap-index.xml", "urlset", "url", {"/"}),
        ):
            with self.subTest(path=path):
                response = self.get(path)
                self.assertEqual(response.status_code, 200)
                root = ElementTree.fromstring(response.content)
                self.assertEqual(root.tag, f"{{{namespace['s']}}}{root_tag}")
                self.assertEqual(
                    {loc.text for loc in root.findall(f"s:{element}/s:loc", namespace)},
                    {f"https://blog.cihar.com{url}" for url in urls},
                )

    def test_archived_comments_render_on_canonical_and_legacy_urls(self):
        submitted_at = datetime(2020, 7, 3, tzinfo=UTC)
        BlogComment.objects.create(
            pk=802,
            post=self.post,
            author=self.author,
            author_name="Original name",
            author_email="original@example.test",
            body="Linked comment",
            submitted_at=submitted_at,
        )
        BlogComment.objects.create(
            pk=801,
            post=self.post,
            author_name="Sample reader",
            author_email="reader@example.test",
            author_url="https://reader.example.test/",
            body="Guest comment",
            submitted_at=submitted_at,
        )
        for path in (self.canonical_path, "/archives/2020/07/01/published-sample/"):
            with self.subTest(path=path):
                response = self.client.get(
                    path, secure=True, headers={"host": "blog.cihar.com"}, follow=True
                )
                self.assertContains(response, 'id="c801"')
                self.assertContains(response, 'id="c802"')
                self.assertContains(response, "Guest comment")
                self.assertContains(response, "Linked comment")
                self.assertContains(response, "Sample reader")
                self.assertContains(response, "Sample Author")
                self.assertContains(response, "https://reader.example.test/")
                self.assertContains(response, gravatar_for_email(self.author.email, 64))
                self.assertNotContains(response, "Original name")
                self.assertNotContains(response, "reader@example.test")
                html = response.content.decode()
                self.assertLess(html.index('id="c801"'), html.index('id="c802"'))

    def test_comments_section_is_omitted_when_empty(self):
        self.assertNotContains(self.get(self.canonical_path), 'id="comments"')

    def test_comment_submission_and_old_admin_are_closed(self):
        request = {"secure": True, "headers": {"host": "blog.cihar.com"}}
        self.assertEqual(
            self.client.post("/comments/post/", **request).status_code, 404
        )
        self.client.force_login(
            get_user_model().objects.create_superuser("comment-admin")
        )
        self.assertEqual(
            self.client.post(
                "/admin/django_comments/comment/add/", **request
            ).status_code,
            404,
        )
