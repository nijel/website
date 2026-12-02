"""Run through the legacy site's manage.py shell to write a Django JSON fixture."""

from datetime import datetime
from unittest.mock import patch

from django.core.management import call_command
from django.core.serializers.json import DjangoJSONEncoder
from django.db import connection, transaction


class FixtureEncoder(DjangoJSONEncoder):
    def default(self, value):
        if isinstance(value, datetime):
            return value.isoformat()
        return super().default(value)


if connection.vendor == "mysql":
    with connection.cursor() as cursor:
        cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")

with (
    transaction.atomic(),
    patch("django.core.serializers.json.DjangoJSONEncoder", FixtureEncoder),
):
    call_command(
        "dumpdata",
        "auth.user",
        "auth.group",
        "sites.site",
        "posts.blogentry",
        "taggit.tag",
        "taggit.taggeditem",
        "django_comments.comment",
        "django_comments.commentflag",
        "admin.logentry",
        "contenttypes.contenttype",
        "--all",
        "--format=json",
    )
