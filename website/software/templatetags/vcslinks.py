from django.template import Library
from django.template.loader import render_to_string

register = Library()


@register.simple_tag
def githublink(project, repository):
    """
    Link to GitHub repository.
    Usage:

    {% githublink project repository %}
    """
    return render_to_string(
        "website/software/gitlink.html",
        {
            "checkout": "https://github.com/%s/%s.git" % (project, repository),
            "browser": "https://github.com/%s/%s" % (project, repository),
            "issues": "https://github.com/%s/%s/issues" % (project, repository),
            "host": "GitHub",
            "project": project,
            "repository": repository,
            "ohlohid": repository,
        },
    )
