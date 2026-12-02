import json
import sys
from collections import Counter
from datetime import datetime
from ipaddress import ip_address
from pathlib import Path
from zoneinfo import ZoneInfo

from django.apps import apps
from django.contrib.contenttypes.models import ContentType
from django.contrib.sites.models import Site
from django.core import serializers
from django.core.management.base import BaseCommand, CommandError
from django.core.serializers.base import DeserializationError
from django.db import DatabaseError, connection, models, transaction
from psycopg import sql

IMPORT_MODELS = (
    "auth.user",
    "auth.group",
    "sites.site",
    "posts.blogentry",
    "taggit.tag",
    "taggit.taggeditem",
    "django_comments.comment",
    "django_comments.commentflag",
    "admin.logentry",
)
CONTENT_TYPES = "contenttypes.contenttype"
RETIRED_LOG_TYPES = {("comments", "comment"), ("tagging", "tag")}


def read_fixture(path: str) -> dict[str, dict[int, dict]]:
    try:
        records = (
            json.load(sys.stdin)
            if path == "-"
            else json.loads(Path(path).read_text(encoding="utf-8"))
        )
    except (OSError, UnicodeError, json.JSONDecodeError):
        raise CommandError("Could not read the Django JSON fixture.") from None
    if not isinstance(records, list):
        raise CommandError("Expected a Django JSON array of records.")

    by_model = {label: {} for label in (*IMPORT_MODELS, CONTENT_TYPES)}
    for record in records:
        if not isinstance(record, dict):
            raise CommandError("Invalid record in the Django JSON fixture.")
        label = record.get("model")
        if not isinstance(label, str) or label not in by_model:
            raise CommandError("Unexpected model in the Django JSON fixture.")
        pk, fields = record.get("pk"), record.get("fields")
        if type(pk) is not int or not isinstance(fields, dict) or pk in by_model[label]:
            raise CommandError(f"Expected unique explicit integer IDs for {label}.")
        by_model[label][pk] = fields
    return by_model


def prepare_fixture(
    records: dict[str, dict[int, dict]], source_zone: ZoneInfo
) -> Counter:
    source_types = {
        pk: (fields.get("app_label"), fields.get("model"))
        for pk, fields in records.pop(CONTENT_TYPES).items()
    }
    target_types = {
        (app, model): pk
        for app, model, pk in ContentType.objects.values_list(
            "app_label", "model", "pk"
        )
    }
    posts = records["posts.blogentry"]
    if not posts or records["sites.site"].get(1, {}).get("domain") != "blog.cihar.com":
        raise CommandError(
            "The fixture must contain posts and the blog Site with ID 1."
        )
    if not records["auth.user"]:
        raise CommandError("The fixture must contain the legacy user account.")

    changes = Counter()
    for label, rows in records.items():
        opts = apps.get_model(label)._meta
        fields = [
            field
            for field in (*opts.local_fields, *opts.local_many_to_many)
            if field.serialize
        ]
        required = {field.name for field in fields}
        for values in rows.values():
            if values.keys() != required:
                raise CommandError(f"Unexpected or missing fields in {label}.")
            for field in fields:
                value = values[field.name]
                if field.many_to_many and value != []:
                    raise CommandError(
                        f"Review legacy authorization in {label}.{field.name}."
                    )
                if field.many_to_one and value is not None and type(value) is not int:
                    raise CommandError("Export the fixture without natural keys.")
                if isinstance(field, models.DateTimeField) and (
                    value is not None or not field.null
                ):
                    values[field.name] = normalize_datetime(
                        value, source_zone, label, field.name
                    )
            if "content_type" in values and values["content_type"] is not None:
                key = source_types.get(values["content_type"])
                if label == "admin.logentry" and key in RETIRED_LOG_TYPES:
                    values["content_type"] = None
                    changes["retired_logs"] += 1
                elif key in target_types:
                    values["content_type"] = target_types[key]
                else:
                    raise CommandError(f"Unmapped content type in {label}.")

    post_type = target_types[("posts", "blogentry")]
    post_keys = {str(pk) for pk in posts}
    for fields in records["django_comments.comment"].values():
        if (
            fields["content_type"] != post_type
            or str(fields["object_pk"]) not in post_keys
        ):
            raise CommandError(
                "The fixture contains a comment without a matching post."
            )
        address = fields["ip_address"]
        if address is not None:
            try:
                if "%" in address:
                    raise ValueError
                fields["ip_address"] = str(ip_address(address))
            except (TypeError, ValueError):
                fields["ip_address"] = None
                changes["invalid_ips"] += 1
    for fields in records["taggit.taggeditem"].values():
        if fields["content_type"] != post_type or fields["object_id"] not in posts:
            raise CommandError(
                "The fixture contains a tag link without a matching post."
            )

    prague = ZoneInfo("Europe/Prague")
    archive_keys = {
        (
            datetime.fromisoformat(fields["date"]).astimezone(prague).date(),
            fields["slug"],
        )
        for fields in posts.values()
    }
    if len(archive_keys) != len(posts):
        raise CommandError("The fixture contains duplicate Prague archive URLs.")
    return changes


def normalize_datetime(
    value: str, source_zone: ZoneInfo, label: str, field: str
) -> str:
    try:
        date = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        raise CommandError(f"Invalid source datetime in {label}.{field}.") from None
    if date.tzinfo is None:
        date = date.replace(tzinfo=source_zone)
        if date.utcoffset() != date.replace(fold=1).utcoffset():
            raise CommandError(f"Ambiguous source datetime in {label}.{field}.")
    return date.isoformat()


def load_fixture(records: dict[str, dict[int, dict]], *, dry_run: bool) -> None:
    tables = [apps.get_model(label)._meta.db_table for label in IMPORT_MODELS]
    with transaction.atomic(durable=True), connection.cursor() as cursor:
        cursor.execute(
            sql.SQL("LOCK TABLE {} IN SHARE ROW EXCLUSIVE MODE").format(
                sql.SQL(", ").join(map(sql.Identifier, tables))
            )
        )
        if any(
            apps.get_model(label).objects.exists()
            for label in IMPORT_MODELS
            if label != "sites.site"
        ):
            raise CommandError(
                "The PostgreSQL target must be freshly migrated and empty."
            )
        placeholder = {"pk": 1, "domain": "example.com", "name": "example.com"}
        if Site.objects.exclude(**placeholder).exists():
            raise CommandError(
                "The PostgreSQL target already contains configured Sites."
            )
        Site.objects.filter(**placeholder).delete()

        for label in IMPORT_MODELS:
            fixture = (
                {"model": label, "pk": pk, "fields": fields}
                for pk, fields in records[label].items()
            )
            try:
                for obj in serializers.deserialize("python", fixture):
                    obj.save(force_insert=True)
            except (DatabaseError, DeserializationError, ValueError):
                raise CommandError(
                    f"PostgreSQL rejected a fixture record in {label}."
                ) from None
        try:
            cursor.execute("SET CONSTRAINTS ALL IMMEDIATE")
        except DatabaseError as exc:
            table = exc.__cause__.diag.table_name
            raise CommandError(
                f"PostgreSQL rejected a relationship in {table}."
            ) from None

        # RESTART is transactional, so a dry run rolls back the sequence changes too.
        for label, table in zip(IMPORT_MODELS, tables, strict=True):
            next_id = max(records[label], default=0) + 1
            cursor.execute(
                sql.SQL("ALTER TABLE {} ALTER COLUMN id RESTART WITH {}").format(
                    sql.Identifier(table), sql.Literal(next_id)
                )
            )
        if dry_run:
            transaction.set_rollback(True)


class Command(BaseCommand):
    help = "Import a legacy Django JSON fixture into PostgreSQL."
    requires_migrations_checks = True

    def add_arguments(self, parser):
        parser.add_argument(
            "fixture", help="Path to the Django JSON fixture or - for stdin."
        )
        parser.add_argument(
            "--dry-run", action="store_true", help="Validate and roll back the load."
        )
        parser.add_argument(
            "--source-time-zone",
            required=True,
            choices=("Europe/Prague", "UTC"),
            help="Timezone for source datetimes without an offset.",
        )

    def handle(self, *args, **options):
        if connection.vendor != "postgresql":
            raise CommandError("The target database must be PostgreSQL.")
        records = read_fixture(options["fixture"])
        changes = prepare_fixture(records, ZoneInfo(options["source_time_zone"]))
        load_fixture(records, dry_run=options["dry_run"])
        for label, rows in records.items():
            self.stdout.write(f"{label}: {len(rows)}")
        self.stdout.write(
            f"Cleared {changes['invalid_ips']} invalid comment IP addresses."
        )
        self.stdout.write(
            f"Cleared content types on {changes['retired_logs']} retired admin log references."
        )
        self.stdout.write(
            "Dry run rolled back." if options["dry_run"] else "Import committed."
        )
