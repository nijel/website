from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("posts", "0010_archive_blog_comments")]

    operations = [
        migrations.RunSQL(
            [
                "DROP TABLE IF EXISTS django_comment_flags",
                "DROP TABLE IF EXISTS django_comments",
            ]
        )
    ]
