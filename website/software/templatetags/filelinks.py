from django.template import Library, Node, Variable, TemplateSyntaxError
from django.core.paginator import Paginator
from posts.models import BlogEntry
from tagging.models import Tag, TaggedItem
from django.template.loader import render_to_string
from django.core.cache import cache
import os
from django.utils.translation import ugettext as _, ungettext
from django.utils.safestring import mark_safe
from django.conf import settings

register = Library()

def filesizeformat(bytes):
    """
    Formats the value like a 'human-readable' file size (i.e. 13 KB, 4.1 MB,
    102 bytes, etc).
    """
    try:
        bytes = float(bytes)
    except (TypeError,ValueError,UnicodeDecodeError):
        return _(u"0 bytes")

    if bytes < 1024:
        return ungettext("%(size)d byte", "%(size)d bytes", bytes) % {'size': bytes}
    if bytes < 1024 * 1024:
        return _("%.1f KiB") % (bytes / 1024)
    if bytes < 1024 * 1024 * 1024:
        return _("%.1f MiB") % (bytes / (1024 * 1024))
    return _("%.1f GiB") % (bytes / (1024 * 1024 * 1024))

class FileLinkNode(Node):
    def __init__(self, name, text):
        self.name = Variable(name)
        self.text = Variable(text)

    def render(self, context):
        name = self.name.resolve(context)
        text = self.text.resolve(context)
        try:
            size = filesizeformat(os.path.getsize(os.path.join(settings.FILES_PATH, name)))
        except os.error:
            size = filesizeformat(0)

        return mark_safe('<a href="http://dl.cihar.com/%(name)s">%(text)s (%(size)s)</a>' % {
            'name': name,
            'text': text,
            'size': size,
        })

@register.tag
def filelink(parser, token):
    """
    Usage:

    {% filelink name text %}
    """

    bits = token.split_contents()
    if len(bits) != 3:
        raise TemplateSyntaxError, 'filelink needs 2 arguments (got %d = %s)' % (len(bits), bits)

    name = bits[1]
    text = bits[2]

    return FileLinkNode(name, text)

