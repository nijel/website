from django import template
from django.conf import settings
from django.utils.translation import gettext as _

from posts.models import BlogEntry

register = template.Library()


@register.inclusion_tag("website/blog_embed.html")
def blogposts(tag_slug, title=None, count=5):
    if title is None:
        title = _("Blog posts tagged %(tag)s")

    posts = BlogEntry.objects.published()
    if tag_slug:
        posts = posts.filter(tags__slug=tag_slug)
    return {
        "posts": posts.order_by("-date")[:count],
        "tag": tag_slug,
        "title": title % {"tag": tag_slug},
        "blog_origin": settings.BLOG_ORIGIN,
    }
