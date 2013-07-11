from django.template import Library, Node, Variable, TemplateSyntaxError
from django.template.loader import render_to_string

register = Library()

class GitHubLinkNode(Node):
    def __init__(self, project, repository, ohlohid = None, snapshots = None):
        self.project = Variable(project)
        self.repository = Variable(repository)
        self.ohlohid = ohlohid
        if snapshots is None:
            self.snapshots = Variable(repository)
        else:
            self.snapshots = Variable(snapshots)

    def render(self, context):
        project = self.project.resolve(context)
        repository = self.repository.resolve(context)
        snapshots = self.snapshots.resolve(context)

        return render_to_string('software/gitlink.html', {
            'checkout': 'git://github.com/%s/%s.git' % (project, repository),
            'browser': 'http://github.com/%s/%s' % (project, repository),
            'issues': 'http://github.com/%s/%s/issues' % (project, repository),
            'host': 'GitHub',
            'project': project,
            'repository': repository,
            'snapshots': snapshots,
            'ohlohid': self.ohlohid,
            })

@register.tag
def githublink(parser, token):
    """
    Usage:

    {% githublink project repository [ohloh] [snapshots] %}
    """

    bits = token.split_contents()
    if len(bits) > 5 or len(bits) < 3:
        raise TemplateSyntaxError, 'githublink needs 2 or 3 or 4 arguments (got %d = %s)' % (len(bits), bits)

    project = bits[1]
    repository = bits[2]

    if len(bits) >= 5:
        snapshots = bits[4]
    else:
        snapshots = None

    if len(bits) >= 4:
        ohloh = bits[3]
    else:
        ohloh = None

    return GitHubLinkNode(project, repository, ohloh, snapshots)

class GitLinkNode(Node):
    def __init__(self, project, repository, ohlohid = None, snapshots = None):
        self.project = Variable(project)
        self.repository = Variable(repository)
        self.ohlohid = ohlohid
        if snapshots is None:
            self.snapshots = Variable(project)
        else:
            self.snapshots = Variable(snapshots)

    def render(self, context):
        project = self.project.resolve(context)
        repository = self.repository.resolve(context)
        snapshots = self.snapshots.resolve(context)

        return render_to_string('software/gitlink.html', {
            'checkout': 'git://gitorious.org/%s/%s.git' % (project, repository),
            'browser': 'http://gitorious.org/%s/%s' % (project, repository),
            'host': 'Gitorious',
            'project': project,
            'repository': repository,
            'snapshots': snapshots,
            'ohlohid': self.ohlohid,
            })

@register.tag
def gitlink(parser, token):
    """
    Usage:

    {% gitlink project repository [ohloh] [snapshots] %}
    """

    bits = token.split_contents()
    if len(bits) > 5 or len(bits) < 3:
        raise TemplateSyntaxError, 'gitlink needs 2 or 3 or 4 arguments (got %d = %s)' % (len(bits), bits)

    project = bits[1]
    repository = bits[2]

    if len(bits) >= 5:
        snapshots = bits[4]
    else:
        snapshots = None

    if len(bits) >= 4:
        ohloh = bits[3]
    else:
        ohloh = None

    return GitLinkNode(project, repository, ohloh, snapshots)


class RepoLinkNode(Node):
    def __init__(self, project, ohlohid = None, snapshots = None):
        self.project = Variable(project)
        self.ohlohid = ohlohid
        if snapshots is None:
            self.snapshots = Variable(project)
        else:
            self.snapshots = Variable(snapshots)

    def render(self, context):
        project = self.project.resolve(context)
        snapshots = self.snapshots.resolve(context)

        return render_to_string('software/gitlink.html', {
            'checkout': 'git://repo.or.cz/%s.git' % project,
            'browser': 'http://repo.or.cz/w/%s.git' % project,
            'host': 'repo.or.cz',
            'project': project,
            'snapshots': snapshots,
            'ohlohid': self.ohlohid,
            })

@register.tag
def repolink(parser, token):
    """
    Usage:

    {% repolink project [ohloh] [snapshots] %}
    """

    bits = token.split_contents()
    if len(bits) > 5 or len(bits) < 3:
        raise TemplateSyntaxError, 'repolink needs 1 or 2 or 3 arguments (got %d = %s)' % (len(bits), bits)

    project = bits[1]

    if len(bits) >= 4:
        snapshots = bits[3]
    else:
        snapshots = None

    if len(bits) >= 3:
        ohloh = bits[2]
    else:
        ohloh = None

    return RepoLinkNode(project, ohloh, snapshots)



