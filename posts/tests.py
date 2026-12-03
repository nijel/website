import json
from datetime import UTC, datetime, timedelta
from io import StringIO
from unittest import skipUnless
from unittest.mock import patch

from django.contrib.admin.models import LogEntry
from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
from django.contrib.contenttypes.models import ContentType
from django.contrib.sites.models import Site
from django.core import serializers
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection
from django.test import TestCase, TransactionTestCase, override_settings
from django.urls import reverse
from django_comments.models import Comment, CommentFlag
from taggit.models import Tag, TaggedItem

from posts.models import BlogEntry


@skipUnless(connection.vendor == "postgresql", "PostgreSQL import")
@override_settings(ALLOWED_HOSTS=["blog.cihar.com"], ROOT_URLCONF="blog.urls")
class LegacyImportTests(TransactionTestCase):
    def setUp(self):
        publication = datetime(2020, 7, 2, 0, 30, 0, 123456)
        records = (
            User(
                id=5,
                username="legacy-author",
                date_joined=publication,
                last_login=datetime(2020, 7, 2, 0, 30, 0, 123456, tzinfo=UTC),
            ),
            Site(id=1, domain="blog.cihar.com", name="Blog"),
            BlogEntry(
                id=8,
                title="Imported article",
                slug="imported",
                author_id=5,
                date=publication,
                body="One\r\nTwo",
                _body_rendered="<p>Legacy HTML</p>",
            ),
            Tag(id=2, name="Debian", slug="debian"),
            TaggedItem(id=1, tag_id=2, content_type_id=99, object_id=8),
            Comment(
                id=10,
                content_type_id=99,
                object_pk="8",
                site_id=1,
                comment="Imported comment\r\nSecond line",
                ip_address="::ffff:192.0.",
                submit_date=publication,
            ),
            CommentFlag(
                id=3, user_id=5, comment_id=10, flag="test-flag", flag_date=publication
            ),
            LogEntry(
                id=9,
                user_id=5,
                content_type_id=98,
                action_flag=1,
                action_time=publication,
            ),
            ContentType(id=98, app_label="comments", model="comment"),
            ContentType(id=99, app_label="posts", model="blogentry"),
        )
        self.fixture = serializers.serialize("python", records)

    def run_import(self, *, dry_run=False):
        output = StringIO()
        fixture = json.dumps(self.fixture, default=datetime.isoformat)
        with patch("sys.stdin", StringIO(fixture)):
            call_command(
                "import_legacy_blog",
                "-",
                source_time_zone="Europe/Prague",
                dry_run=dry_run,
                stdout=output,
            )
        return output.getvalue()

    def test_import_preserves_content_and_resets_sequences(self):
        self.assertIn("Dry run rolled back.", self.run_import(dry_run=True))
        self.assertFalse(BlogEntry.objects.exists())
        self.assertEqual(Site.objects.get(pk=1).domain, "example.com")

        self.assertIn("Import committed.", self.run_import())
        post = BlogEntry.objects.get(pk=8)
        self.assertEqual(post.date, datetime(2020, 7, 1, 22, 30, 0, 123456, tzinfo=UTC))
        self.assertEqual(post.body.raw, "One\r\nTwo")
        self.assertEqual(post.body.rendered, "<p>Legacy HTML</p>")
        self.assertEqual(post.tags.get().name, "Debian")
        comment = Comment.objects.get(pk=10)
        self.assertEqual(comment.comment, "Imported comment\r\nSecond line")
        self.assertIsNone(comment.ip_address)
        self.assertEqual(comment.content_type, ContentType.objects.get_for_model(post))
        self.assertEqual(CommentFlag.objects.get(pk=3).comment_id, comment.pk)
        self.assertIsNone(LogEntry.objects.get(pk=9).content_type_id)
        response = self.client.get(
            post.get_absolute_url(), headers={"host": "blog.cihar.com"}
        )
        self.assertContains(response, "Imported comment")
        self.assertEqual(
            User.objects.get(pk=5).last_login,
            datetime(2020, 7, 2, 0, 30, 0, 123456, tzinfo=UTC),
        )
        self.assertEqual(User.objects.create(username="next-user").pk, 6)
        with self.assertRaisesMessage(CommandError, "target must be freshly migrated"):
            self.run_import()

    def test_dry_run_checks_deferred_foreign_keys_and_rolls_back(self):
        post = next(
            record for record in self.fixture if record["model"] == "posts.blogentry"
        )
        post["fields"]["author"] = 9999
        with self.assertRaisesMessage(CommandError, "rejected a relationship"):
            self.run_import(dry_run=True)
        self.assertFalse(BlogEntry.objects.exists())
        self.assertFalse(User.objects.exists())
        self.assertEqual(Site.objects.get(pk=1).domain, "example.com")


class PublishingTests(TestCase):
    def test_staff_login_and_post_creation_in_admin(self):
        admin = get_user_model().objects.create_superuser(
            "sample-editor", password="sample-editor-test-password"
        )
        add_url = reverse("admin:posts_blogentry_add")
        login_url = reverse("admin:login")
        self.assertRedirects(self.client.get(add_url), f"{login_url}?next={add_url}")
        response = self.client.post(
            login_url,
            {
                "username": admin.username,
                "password": "sample-editor-test-password",
                "next": add_url,
            },
        )
        self.assertRedirects(response, add_url)

        response = self.client.post(
            add_url,
            {
                "title": "Admin publishing example",
                "slug": "admin-publishing-example",
                "date_0": "2020-07-02",
                "date_1": "09:00:00",
                "body": "**Rendered** summary with a [link](https://example.test/).\n\nSecond paragraph.",
                "body_markup_type": "markdown",
                "language": "cs_CZ",
                "tags": "Debian",
            },
        )
        self.assertRedirects(response, reverse("admin:posts_blogentry_changelist"))
        post = BlogEntry.objects.get(slug="admin-publishing-example")
        self.assertEqual(post.author, admin)
        self.assertEqual(post.date, datetime(2020, 7, 2, 7, tzinfo=UTC))
        self.assertCountEqual(post.tags.names(), ["Czech", "Debian"])
        self.assertIn("<strong>Rendered</strong>", post.body.rendered)
        self.assertEqual(post.summary, "Rendered summary with a link.")

    def test_restructuredtext_post_preserves_explicit_summary(self):
        author = get_user_model().objects.create_user("sample-author")
        post = BlogEntry.objects.create(
            author=author,
            title="Legacy markup example",
            slug="legacy-markup",
            date=datetime(2020, 7, 2, tzinfo=UTC),
            body="An **important** example.",
            body_markup_type="restructuredtext",
            summary="Editorial summary.",
        )
        post.refresh_from_db()
        self.assertHTMLEqual(
            post.body.rendered, "<p>An <strong>important</strong> example.</p>"
        )
        self.assertEqual(post.summary, "Editorial summary.")
        self.assertEqual(list(post.tags.names()), ["English"])

    def test_auto_summary_uses_first_readable_line_of_rendered_html(self):
        author = get_user_model().objects.create_user("sample-author")
        long_paragraph = " ".join(["Unwrapped text."] * 10)
        examples = (
            (
                "<p>Čes<em>ko</em>, a\n<a href='/example'>link</a>"
                "&nbsp;&amp; <code>uv run</code>.<br>Second line.</p>",
                "Česko, a link & uv run.",
            ),
            (f"<p>{long_paragraph}</p><p>Second paragraph.</p>", long_paragraph),
            ("<h2>A heading</h2><p>Following paragraph.</p>", "A heading"),
            ("<ul><li>First item</li><li>Second item</li></ul>", "First item"),
            ("<ol><li><img alt='Image'></li><li>Text item</li></ol>", "Text item"),
            ("<pre><code>skip()</code></pre><p>A paragraph.</p>", "A paragraph."),
            ("<p><img src='/sample.png' alt='Image only'></p>", ""),
        )
        for index, (body, expected) in enumerate(examples):
            with self.subTest(body=body):
                post = BlogEntry.objects.create(
                    author=author,
                    title="HTML summary example",
                    slug=f"html-summary-{index}",
                    date=datetime(2020, 7, 2, tzinfo=UTC),
                    body=body,
                    body_markup_type="html",
                )
                post.refresh_from_db()
                self.assertEqual(post.summary, expected)


class BlogCommandTests(TestCase):
    def test_seed_sample_can_run_twice(self):
        for _ in range(2):
            call_command("seedsample", stdout=StringIO())
        self.assertEqual(
            get_user_model().objects.filter(username="sample-author").count(), 1
        )
        self.assertEqual(BlogEntry.objects.count(), 1)
        post = BlogEntry.objects.published().get(slug="sample-post")
        self.assertEqual(post.title, "Sample blog post")
        self.assertTrue(post.tags.filter(slug="debian").exists())

    def test_dumpblog_exports_only_tagged_posts_with_raw_markup(self):
        author = get_user_model().objects.create_user("sample-author")
        dated = datetime(2020, 7, 2, tzinfo=UTC)
        for slug, date, tagged in (
            ("newer-example", dated + timedelta(days=1), True),
            ("unrelated-example", dated, False),
            ("older-example", dated, True),
        ):
            post = BlogEntry.objects.create(
                author=author,
                title=slug,
                slug=slug,
                date=date,
                body="**Exported** markup.",
                summary="Export summary.",
            )
            if tagged:
                post.tags.add("Debian")

        result = StringIO()
        call_command("dumpblog", "debian", stdout=result)
        posts = json.loads(result.getvalue())
        self.assertEqual(
            [post["slug"] for post in posts], ["older-example", "newer-example"]
        )
        self.assertEqual(
            posts[0],
            {
                "title": "older-example",
                "slug": "older-example",
                "date": "2020-07-02T00:00:00Z",
                "body": "**Exported** markup.",
                "body_markup_type": "markdown",
                "summary": "Export summary.",
                "image": "",
                "image_url": "",
            },
        )
