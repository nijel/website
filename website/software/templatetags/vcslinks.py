from django.template import Library, Node, Variable, TemplateSyntaxError
from django.template.loader import render_to_string

register = Library()


@register.simple_tag
def githublink(project, repository):
    """
    Link to GitHub repository.
    Usage:

    {% githublink project repository %}
    """
    return render_to_string('software/gitlink.html', {
        'checkout': 'https://github.com/%s/%s.git' % (project, repository),
        'browser': 'http://github.com/%s/%s' % (project, repository),
        'issues': 'http://github.com/%s/%s/issues' % (project, repository),
        'host': 'GitHub',
        'project': project,
        'repository': repository,
        'ohlohid': repository,
        })

@register.simple_tag
def gitlink(project, repository):
    """
    Link to gitorious repository.

    Usage:

    {% gitlink project repository %}
    """
    return render_to_string('software/gitlink.html', {
        'checkout': 'git://gitorious.org/%s/%s.git' % (project, repository),
        'browser': 'http://gitorious.org/%s/%s' % (project, repository),
        'host': 'Gitorious',
        'project': project,
        'repository': repository,
        'ohlohid': repository,
        })
