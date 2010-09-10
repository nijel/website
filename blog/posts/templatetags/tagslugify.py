from django import template
from django.template.defaultfilters import stringfilter
from django.template.defaultfilters import slugify

register = template.Library()

@register.filter
@stringfilter
def tagslugify(value):
    return slugify(value.replace(' ', '_'))
