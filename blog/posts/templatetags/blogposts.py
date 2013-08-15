from django.template import Library, Node, Variable, TemplateSyntaxError
from posts.models import BlogEntry
from tagging.models import Tag, TaggedItem
from django.template.loader import render_to_string
import datetime

register = Library()

@register.simple_tag
def blogposts(tagname, title=None, count=None):
    if count is None:
        count = 5

    if title is None:
        title = 'Blog posts tagged %(tag)s'

    if tagname == '':
        posts = BlogEntry.objects.all()
    else:
        posts = BlogEntry.objects.filter(tags__name=tagname)
    posts = posts.filter(date__lte = datetime.datetime.now()).order_by('-date')[:count]

    return render_to_string('blog_embed.html', {
        'posts': posts,
        'tag': tagname,
        'title': title % {'tag': tagname},
        })
