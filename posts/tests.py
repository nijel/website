import json
from datetime import UTC, datetime
from io import StringIO
from unittest import skipUnless
from unittest.mock import patch

from django.contrib.admin.models import LogEntry
from django.contrib.auth.models import User
from django.contrib.contenttypes.models import ContentType
from django.contrib.sites.models import Site
from django.core import serializers
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection
from django.test import TransactionTestCase, override_settings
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
