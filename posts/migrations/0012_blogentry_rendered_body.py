from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("posts", "0011_drop_legacy_comment_tables")]

    operations = [
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.RenameField(
                    model_name="blogentry",
                    old_name="_body_rendered",
                    new_name="body_rendered",
                ),
                migrations.AlterField(
                    model_name="blogentry",
                    name="body_rendered",
                    field=models.TextField(db_column="_body_rendered", editable=False),
                ),
                migrations.AlterField(
                    model_name="blogentry",
                    name="body_markup_type",
                    field=models.CharField(
                        choices=[("html", "HTML"), ("markdown", "Markdown")],
                        default="markdown",
                        max_length=30,
                    ),
                ),
            ],
        ),
    ]
