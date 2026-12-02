import json
from django.core.management.base import BaseCommand
from django.core.serializers.json import DjangoJSONEncoder
from taggit.models import Tag
from posts.models import BlogEntry


class Command(BaseCommand):
    def add_arguments(self, parser):
        parser.add_argument("tag", help="Tag to export")

    def handle(self, *args, **options):
        tag = Tag.objects.get(slug=options["tag"])
        result = []
        for post in BlogEntry.objects.filter(tags=tag).order_by("date").iterator():
            result.append(
                {
                    "title": post.title,
                    "slug": post.slug,
                    "date": post.date,
                    "body": post.body.raw,
                    "body_markup_type": post.body_markup_type,
                    "summary": post.summary,
                    "image": post.image,
                    "image_url": post.image_url,
                }
            )
        self.stdout.write(json.dumps(result, indent=2, cls=DjangoJSONEncoder))
