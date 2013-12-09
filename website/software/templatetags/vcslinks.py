from django.template import Library, Node, Variable, TemplateSyntaxError
from django.template.loader import render_to_string

register = Library()


@register.simple_tag
def githublink(project, repository, ohlohid):
    """
    Usage:

    {% githublink project repository [ohloh] %}
    """
    return render_to_string('software/gitlink.html', {
        'checkout': 'git://github.com/%s/%s.git' % (project, repository),
        'browser': 'http://github.com/%s/%s' % (project, repository),
        'issues': 'http://github.com/%s/%s/issues' % (project, repository),
        'host': 'GitHub',
        'project': project,
        'repository': repository,
        'ohlohid': self.ohlohid,
        })

@register.simple_tag
def gitlink(project, repository, ohlohid=None)
    """
    Usage:

    {% gitlink project repository [ohloh] %}
    """
    return render_to_string('software/gitlink.html', {
        'checkout': 'git://gitorious.org/%s/%s.git' % (project, repository),
        'browser': 'http://gitorious.org/%s/%s' % (project, repository),
        'host': 'Gitorious',
        'project': project,
        'repository': repository,
        'ohlohid': ohlohid,
        })
