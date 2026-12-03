import json
from datetime import UTC, datetime, timedelta
from importlib import import_module
from io import StringIO

from django.apps import apps
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.contrib.sites.models import Site
from django.core.management import call_command
from django.db import connection
from django.test import TestCase
from django.urls import reverse
from django_comments.models import Comment as LegacyComment

from posts.models import BlogComment, BlogEntry


class CommentArchiveMigrationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = get_user_model().objects.create_user("sample-author")
        cls.post = BlogEntry.objects.create(
            author=cls.author,
            title="Archive example",
            slug="archive-example",
            date=datetime(2020, 7, 2, tzinfo=UTC),
        )
        cls.submitted_at = datetime(2020, 7, 3, 10, 5, 0, 123456, tzinfo=UTC)
        cls.legacy_comment = LegacyComment.objects.create(
            pk=800,
            content_object=cls.post,
            site_id=settings.SITE_ID,
            user=cls.author,
            user_name="Original name",
            user_email="reader@example.test",
            user_url="https://example.test/",
            comment="Česko\r\nSecond line.",
            submit_date=cls.submitted_at,
            ip_address="192.0.2.1",
        )

    def archive_comments(self):
        migration = import_module("posts.migrations.0010_archive_blog_comments")
        migration.archive_blog_comments(apps, connection.schema_editor())

    def test_archives_only_visible_comments_for_the_blog_site(self):
        other_site = Site.objects.create(domain="other.example.test", name="Other")
        for fields in (
            {"is_public": False},
            {"is_removed": True},
            {"site_id": other_site.pk},
            {"content_type": ContentType.objects.get_for_model(Site)},
        ):
            legacy = LegacyComment(
                content_type_id=self.legacy_comment.content_type_id,
                object_pk=str(self.post.pk),
                site_id=settings.SITE_ID,
                comment="Excluded comment",
            )
            for name, value in fields.items():
                setattr(legacy, name, value)
            legacy.save()

        self.archive_comments()

        archived = BlogComment.objects.get()
        self.assertEqual(archived.pk, self.legacy_comment.pk)
        self.assertEqual(archived.post, self.post)
        self.assertEqual(archived.author, self.author)
        self.assertEqual(archived.author_name, self.legacy_comment.user_name)
        self.assertEqual(archived.author_email, self.legacy_comment.user_email)
        self.assertEqual(archived.author_url, self.legacy_comment.user_url)
        self.assertEqual(archived.body, self.legacy_comment.comment)
        self.assertEqual(archived.submitted_at, self.submitted_at)
        self.assertEqual(LegacyComment.objects.count(), 5)
        later = BlogComment.objects.create(
            post=self.post, body="Later comment", submitted_at=self.submitted_at
        )
        self.assertGreater(later.pk, archived.pk)

    def test_visible_orphan_aborts_backfill(self):
        orphan = LegacyComment.objects.create(
            content_type_id=self.legacy_comment.content_type_id,
            object_pk=str(self.post.pk + 100),
            site_id=settings.SITE_ID,
            comment="Orphaned comment",
        )
        with self.assertRaisesMessage(
            RuntimeError, f"Visible legacy comment {orphan.pk} has no matching post."
        ):
            self.archive_comments()
        self.assertFalse(BlogComment.objects.exists())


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
