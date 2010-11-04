from django.template import Library, Node, Variable, TemplateSyntaxError
from django.template.loader import render_to_string

register = Library()

class SvnLinkNode(Node):
    def __init__(self, name, ohlohid = None, snapshots = None):
        self.name = Variable(name)
        self.ohlohid = ohlohid
        if snapshots is None:
            self.snapshots = Variable(name)
        else:
            self.snapshots = Variable(snapshots)

    def render(self, context):
        name = self.name.resolve(context)
        snapshots = self.snapshots.resolve(context)

        return render_to_string('software/svnlink.html', {
            'name': name,
            'snapshots': snapshots,
            'ohlohid': self.ohlohid,
            })

@register.tag
def svnlink(parser, token):
    """
    Usage:

    {% svnlink name [ohloh] [snapshots] %}
    """

    bits = token.split_contents()
    if len(bits) > 4 or len(bits) < 2:
        raise TemplateSyntaxError, 'svnlink needs 1 or 2 or 3 arguments (got %d = %s)' % (len(bits), bits)

    name = bits[1]

    if len(bits) >= 4:
        snapshots = bits[3]
    else:
        snapshots = None

    if len(bits) >= 3:
        ohloh = bits[2]
    else:
        ohloh = None

    return SvnLinkNode(name, ohloh, snapshots)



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

        return render_to_string('software/repolink.html', {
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



