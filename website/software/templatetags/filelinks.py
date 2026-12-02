from django.template import Library, Node, Variable, TemplateSyntaxError
import os
from django.utils.translation import gettext as _, ngettext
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
    except (TypeError, ValueError, UnicodeDecodeError):
        return _("0 bytes")

    if bytes < 1024:
        return ngettext("%(size)d byte", "%(size)d bytes", bytes) % {"size": bytes}
    if bytes < 1024 * 1024:
        return _("%.1f KiB") % (bytes / 1024)
    if bytes < 1024 * 1024 * 1024:
        return _("%.1f MiB") % (bytes / (1024 * 1024))
    return _("%.1f GiB") % (bytes / (1024 * 1024 * 1024))


class FileLinkNode(Node):
    def __init__(self, name, text, server="https://dl.cihar.com/", fileprefix=None):
        self.name = Variable(name)
        self.server = server
        self.fileprefix = fileprefix
        if text is None:
            self.text = None
        else:
            self.text = Variable(text)

    def render(self, context):
        name = self.name.resolve(context)
        if self.text is None:
            if name[-8:] == ".tar.bz2":
                text = _("Sources tarball, bzip2 compressed")
            elif name[-7:] == ".tar.gz":
                text = _("Sources tarball, gzip compressed")
            elif name[-9:] == ".tar.lzma":
                text = _("Sources tarball, lzma compressed")
            elif name[-7:] == ".tar.xz":
                text = _("Sources tarball, xz compressed")
            elif name[-4:] == ".zip":
                text = _("Sources, zip compressed")
            elif name[-3:] == ".7z":
                text = _("Sources, 7zip compressed")
            else:
                text = os.path.split(name)[1]
        else:
            text = self.text.resolve(context)
            if text == "FILENAME":
                text = os.path.split(name)[1]
        parts = (self.fileprefix, name) if self.fileprefix else (name,)
        try:
            size = filesizeformat(
                os.path.getsize(os.path.join(settings.FILES_PATH, *parts))
            )
        except OSError:
            size = filesizeformat(0)

        return mark_safe(
            '<a href="%(server)s%(name)s">%(text)s (%(size)s)</a>'
            % {
                "server": self.server,
                "name": name,
                "text": text,
                "size": size,
            }
        )


@register.tag
def filelink(parser, token):
    """
    Usage:

    {% filelink name [text] %}
    """

    bits = token.split_contents()
    if len(bits) != 3 and len(bits) != 2:
        raise TemplateSyntaxError(
            "filelink needs 1 or 2 arguments (got %d = %s)" % (len(bits), bits)
        )

    name = bits[1]
    if len(bits) == 3:
        text = bits[2]
    else:
        text = None

    return FileLinkNode(name, text)


@register.tag
def debfilelink(parser, token):
    """
    Usage:

    {% filelink name [text] %}
    """

    bits = token.split_contents()
    if len(bits) != 3 and len(bits) != 2:
        raise TemplateSyntaxError(
            "filelink needs 1 or 2 arguments (got %d = %s)" % (len(bits), bits)
        )

    name = bits[1]
    if len(bits) == 3:
        text = bits[2]
    else:
        text = None

    return FileLinkNode(
        name, text, server="https://debian.cihar.com/", fileprefix="debian"
    )


class DownloadNode(Node):
    def __init__(self, version):
        self.version = Variable(version)

    def render(self, context):
        version = self.version.resolve(context)

        return _("You can download sources for current version %s:") % version


@register.tag
def dlnote(parser, token):
    """
    Usage:

    {% dlnote version %}
    """

    bits = token.split_contents()
    if len(bits) != 2:
        raise TemplateSyntaxError(
            "software needs 1 argument (got %d = %s)" % (len(bits), bits)
        )

    version = bits[1]

    return DownloadNode(version)
