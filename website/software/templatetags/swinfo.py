from django.template import Library, Node, Variable, TemplateSyntaxError
from django.template.loader import render_to_string

from website.software.data import PROGRAMS

register = Library()


class SoftwareNode(Node):
    def __init__(self, name, text):
        self.name = Variable(name)
        if text is None:
            self.text = None
        else:
            self.text = Variable(text)

    def render(self, context):
        name = self.name.resolve(context)

        for p in PROGRAMS:
            if p["id"] == name:
                program = p
                break

        if self.text is None:
            text = program["name"]
        else:
            text = self.text.resolve(context)

        return render_to_string(
            "website/software/listing.html",
            {
                "program": program,
                "title": text,
            },
        )


@register.tag
def swinfo(parser, token):
    """
    Usage:

    {% swinfo name [text] %}
    """

    bits = token.split_contents()
    if len(bits) != 3 and len(bits) != 2:
        raise TemplateSyntaxError(
            "software needs 1 or 2 arguments (got %d = %s)" % (len(bits), bits)
        )

    name = bits[1]
    if len(bits) == 3:
        text = bits[2]
    else:
        text = None

    return SoftwareNode(name, text)
