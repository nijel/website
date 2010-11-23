from django.template import Library, Node, Variable, TemplateSyntaxError
import os
from django.utils.translation import ugettext as _, ungettext
from django.utils.safestring import mark_safe
from django.conf import settings
from glob import glob

register = Library()

def get_tag_name(tag):
    if tag == 'master':
        return _('Development version, it will later become %s.') % '3.5.0'
    if tag == 'themes':
        return _('phpMyAdmin addon themes all in one file.')
    parts = tag.split('_')
    if parts[0] == 'QA':
        return _('Branch for %s releases.') % ('%s.%s' % (parts[1], parts[2]))
    elif parts[0] == 'MAINT':
        return _('Maintenance branch for %s releases.') % ('%s.%s.%s' % (parts[1], parts[2], parts[3]))
    else:
        return tag

class LoadPMAVersionsNode(Node):
    def render(self, context):
        basepath = os.path.join(settings.FILES_PATH, 'phpMyAdmin')
        qa = glob(os.path.join(basepath, 'QA_*'))
        maint = glob(os.path.join(basepath, 'MAINT_*'))
        master = glob(os.path.join(basepath, 'master'))
        theme = glob(os.path.join(basepath, 'themes'))

        versions = []
        for x in master + theme + qa + maint:
            tagname = os.path.basename(x)
            versions.append({
                'tag': tagname,
                'name': get_tag_name(tagname),
                'files': ['phpMyAdmin/%(tag)s/phpMyAdmin-%(tag)s-latest.%(ext)s' % {'tag': tagname, 'ext': ext} for ext in ['tar.bz2', 'tar.gz', 'tar.xz', 'zip']],
            })

        context['pma_versions'] = versions
        return ''

@register.tag
def load_pma_versions(parser, token):
    """
    Usage:

    {% load_pma_versions %}
    """

    return LoadPMAVersionsNode()


