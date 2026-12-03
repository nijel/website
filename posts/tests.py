import json
from datetime import UTC, datetime, timedelta
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from posts.models import BlogComment, BlogEntry


class BlogCommentAdminTests(TestCase):
    def test_staff_can_find_and_manage_comments_in_admin(self):
        admin = get_user_model().objects.create_superuser("sample-moderator")
        changelist = reverse("admin:posts_blogcomment_changelist")
        login = reverse("admin:login")
        self.assertRedirects(self.client.get(changelist), f"{login}?next={changelist}")
        self.client.force_login(admin)

        post = BlogEntry.objects.create(
            author=admin,
            title="Commented article",
            slug="commented-article",
            date=datetime(2020, 7, 2, tzinfo=UTC),
            body="Article content.",
        )
        archived = BlogComment.objects.create(
            post=post,
            author_name="Archive reader",
            body="An archived comment.",
            submitted_at=datetime(2020, 7, 3, tzinfo=UTC),
        )
        data = {
            "post": post.pk,
            "author_name": "Guest reader",
            "body": "A new comment.",
            "submitted_at_0": "2020-07-04",
            "submitted_at_1": "09:00:00",
        }
        response = self.client.post(reverse("admin:posts_blogcomment_add"), data)
        self.assertRedirects(response, changelist)
        comment = BlogComment.objects.get(body=data["body"])
        self.assertEqual(comment.post, post)

        response = self.client.get(changelist)
        self.assertEqual(list(response.context["cl"].result_list), [comment, archived])
        self.assertContains(response, "Commented article")
        self.assertContains(response, "Guest reader")

        response = self.client.get(changelist, {"q": "archived"})
        self.assertEqual(list(response.context["cl"].result_list), [archived])

        change_url = reverse("admin:posts_blogcomment_change", args=[comment.pk])
        response = self.client.get(change_url)
        self.assertContains(
            response, f'<option value="{post.pk}" selected>{post.title}</option>'
        )
        response = self.client.get(
            reverse("admin:autocomplete"),
            {
                "app_label": "posts",
                "model_name": "blogcomment",
                "field_name": "post",
                "term": "Commented",
            },
        )
        self.assertEqual(
            response.json()["results"], [{"id": str(post.pk), "text": post.title}]
        )
        response = self.client.post(change_url, {**data, "body": "Edited comment."})
        self.assertRedirects(response, changelist)
        comment.refresh_from_db()
        self.assertEqual(comment.body, "Edited comment.")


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

        data = {
            "title": "Admin publishing example",
            "slug": "admin-publishing-example",
            "date_0": "2020-07-02",
            "date_1": "09:00:00",
            "body": "**Rendered** summary with a [link](https://example.test/).\n\nSecond paragraph.",
            "body_markup_type": "markdown",
            "language": "cs_CZ",
            "tags": "Debian",
        }
        response = self.client.post(add_url, data)
        self.assertRedirects(response, reverse("admin:posts_blogentry_changelist"))
        post = BlogEntry.objects.get(slug="admin-publishing-example")
        self.assertEqual(post.author, admin)
        self.assertEqual(post.date, datetime(2020, 7, 2, 7, tzinfo=UTC))
        self.assertCountEqual(post.tags.names(), ["Czech", "Debian"])
        self.assertIn("<strong>Rendered</strong>", post.body_rendered)
        self.assertEqual(post.summary, "Rendered summary with a link.")

        stored_html = "<p>Existing archive HTML.</p>"
        BlogEntry.objects.filter(pk=post.pk).update(body_rendered=stored_html)
        change_url = reverse("admin:posts_blogentry_change", args=[post.pk])
        response = self.client.post(
            change_url,
            {**data, "title": "Updated title", "summary": post.summary},
        )
        self.assertRedirects(response, reverse("admin:posts_blogentry_changelist"))
        post.refresh_from_db()
        self.assertEqual(post.title, "Updated title")
        self.assertEqual(post.body_rendered, stored_html)

    def test_markdown_preserves_raw_html_and_explicit_summary(self):
        author = get_user_model().objects.create_user("sample-author")
        post = BlogEntry.objects.create(
            author=author,
            title="Legacy markup example",
            slug="legacy-markup",
            date=datetime(2020, 7, 2, tzinfo=UTC),
            body=(
                'An **important** <span class="sample">example</span>.\n\n'
                "<div>HTML block</div>\n\n"
                "https://example.test/"
            ),
            summary="Editorial summary.",
        )
        post.refresh_from_db()
        self.assertHTMLEqual(
            post.body_rendered,
            '<p>An <strong>important</strong> <span class="sample">example</span>.</p>'
            "<div>HTML block</div><p>https://example.test/</p>",
        )
        self.assertEqual(post.summary, "Editorial summary.")
        self.assertEqual(list(post.tags.names()), ["English"])

    def test_partial_saves_render_the_persisted_body_and_format_together(self):
        author = get_user_model().objects.create_user("sample-author")
        post = BlogEntry.objects.create(
            author=author,
            title="Partial edit",
            slug="partial-edit",
            date=datetime(2020, 7, 2, tzinfo=UTC),
            body="**Before**",
        )
        body_edit = BlogEntry.objects.only("body").get(pk=post.pk)
        body_edit.body = "**After**\n"
        body_edit.save()
        body_edit.refresh_from_db()
        self.assertHTMLEqual(body_edit.body_rendered, "<p><strong>After</strong></p>")

        # This object still has the old source, which the format edit excludes.
        post.body_markup_type = BlogEntry.MarkupType.HTML
        post.save(update_fields=("body_markup_type",))
        post.refresh_from_db()
        self.assertEqual(post.body, "**After**\n")
        self.assertEqual(post.body_rendered, post.body)

        post.body_markup_type = BlogEntry.MarkupType.MARKDOWN
        post.body = "<p>Raw HTML</p>\n"
        post.save(update_fields=("body",))
        post.refresh_from_db()
        self.assertEqual(post.body_markup_type, BlogEntry.MarkupType.HTML)
        self.assertEqual(post.body_rendered, "<p>Raw HTML</p>\n")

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
