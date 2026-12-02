from django import template
from django.conf import settings
from django.utils.translation import gettext as _

from posts.models import BlogEntry

register = template.Library()


@register.inclusion_tag("website/blog_embed.html")
def blogposts(tagname, title=None, count=5):
    if title is None:
        title = _("Blog posts tagged %(tag)s")

    posts = BlogEntry.objects.published()
    if tagname:
        posts = posts.filter(tags__name=tagname)
    return {
        "posts": posts.order_by("-date")[:count],
        "tag": tagname,
        "title": title % {"tag": tagname},
        "blog_origin": settings.BLOG_ORIGIN,
    }
