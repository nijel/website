from django.template import Library
from django.template.loader import render_to_string

register = Library()


@register.simple_tag
def githublink(project: str, repository: str, archived: bool = False) -> str:
    """
    Link to GitHub repository.
    Usage:

    {% githublink project repository %}
    {% githublink project repository archived=True %}
    """
    return render_to_string(
        "website/software/gitlink.html",
        {
            "checkout": "https://github.com/%s/%s.git" % (project, repository),
            "browser": "https://github.com/%s/%s" % (project, repository),
            "issues": "https://github.com/%s/%s/issues" % (project, repository),
            "archived": archived,
            "host": "GitHub",
            "project": project,
            "repository": repository,
        },
    )
