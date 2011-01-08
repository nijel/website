from django.template import Library, Node, Variable, TemplateSyntaxError
from posts.models import BlogEntry
from tagging.models import Tag, TaggedItem
from django.template.loader import render_to_string
import datetime

register = Library()

class BlogPostsNode(Node):
    def __init__(self, tag, title = None, count = None):
        self.tag = Variable(tag)
        if count is None:
            self.count = 5
        else:
            self.count = count
        if title is None:
            self.title = Variable('"Blog posts tagged %(tag)s"')
        else:
            self.title = Variable(title)

    def render(self, context):
        tagname = self.tag.resolve(context)
        title = self.title.resolve(context)
        if tagname == '':
            tag = None
        else:
            try:
                tag = Tag.objects.get(name = tagname)
            except Tag.DoesNotExist:
                tag = None
        if tag is None:
            posts = BlogEntry.objects.all().filter(date__lte = datetime.datetime.now()).order_by('-date')[:self.count]
        else:
            posts = TaggedItem.objects.get_by_model(BlogEntry, tag).filter(date__lte = datetime.datetime.now()).order_by('-date')[:self.count]

        return render_to_string('blog_embed.html', {
            'posts': posts,
            'tag': tag,
            'title': title % {'tag': tagname},
            })

@register.tag
def blogposts(parser, token):
    """
    Usage:

    {% blogposts tag [title] [count] %}
    """

    bits = token.split_contents()
    if len(bits) > 4 or len(bits) < 2:
        raise TemplateSyntaxError, 'blogposts needs 1 or 2 or 3 arguments (got %d = %s)' % (len(bits), bits)

    tag = bits[1]

    if len(bits) >= 3:
        title = bits[2]
    else:
        title = None

    if len(bits) >= 4:
        count = int(bits[3])
    else:
        count = None

    return BlogPostsNode(tag, title, count)


