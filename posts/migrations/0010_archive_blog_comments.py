from django.conf import settings
from django.core.management.color import no_style
from django.db import migrations


VISIBLE_LEGACY_COMMENTS = """
    FROM django_comments AS comment
    JOIN django_content_type AS content_type ON content_type.id = comment.content_type_id
    LEFT JOIN posts_blogentry AS post ON CAST(post.id AS varchar(64)) = comment.object_pk
    WHERE content_type.app_label = 'posts' AND content_type.model = 'blogentry'
      AND comment.site_id = %s AND comment.is_public = %s AND comment.is_removed = %s
"""


def archive_blog_comments(apps, schema_editor):
    connection = schema_editor.connection
    with connection.cursor() as cursor:
        # Fresh installs after removing django-contrib-comments have no source table.
        if "django_comments" not in connection.introspection.table_names(cursor):
            return

        selection = (settings.SITE_ID, True, False)
        cursor.execute(
            f"""
            SELECT comment.id {VISIBLE_LEGACY_COMMENTS} AND post.id IS NULL
            LIMIT 1
            """,
            selection,
        )
        if missing := cursor.fetchone():
            raise RuntimeError(f"Visible legacy comment {missing[0]} has no matching post.")

        cursor.execute(
            f"""
            INSERT INTO posts_blogcomment
                (id, post_id, author_id, author_name, author_email, author_url, body, submitted_at)
            SELECT comment.id, post.id, comment.user_id, comment.user_name,
                   comment.user_email, comment.user_url, comment.comment, comment.submit_date
            {VISIBLE_LEGACY_COMMENTS}
            """,
            selection,
        )
        comment_model = apps.get_model("posts", "BlogComment")
        for statement in connection.ops.sequence_reset_sql(no_style(), [comment_model]):
            cursor.execute(statement)


class Migration(migrations.Migration):
    dependencies = [
        ("posts", "0009_blog_comment"),
        ("contenttypes", "0002_remove_content_type_name"),
    ]

    operations = [migrations.RunPython(archive_blog_comments)]
