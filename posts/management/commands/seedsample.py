from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone
from taggit.models import Tag

from posts.models import BlogEntry


class Command(BaseCommand):
    help = "Create a synthetic post for local development."

    def handle(self, *args, **options):
        author, _ = get_user_model().objects.get_or_create(
            username="sample-author",
            defaults={"first_name": "Sample", "last_name": "Author"},
        )
        post = BlogEntry.objects.filter(author=author, slug="sample-post").first()
        if post is None:
            post = BlogEntry.objects.create(
                author=author,
                slug="sample-post",
                title="Sample blog post",
                body="A synthetic example shared by the blog and website.",
                date=timezone.now() - timedelta(days=1),
            )
        tag, _ = Tag.objects.get_or_create(slug="debian", defaults={"name": "Debian"})
        post.tags.add(tag)
