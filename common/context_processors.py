from django.conf import settings
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

BLOG_LINKS = (
    ("https://blog.cihar.com/", _("Blog"), None),
    ("https://blog.cihar.com/rss.xml", _("Blog RSS feed"), None),
    ("https://blog.cihar.com/atom.xml", _("Blog Atom feed"), None),
)

PROFILE_LINKS = (
    (
        "blog/share/mastodon.svg",
        ("https://mastodon.social/@nijel", _("Mastodon")),
        ("https://fosstodon.org/@weblate", _("Mastodon for Weblate")),
    ),
    (
        "website/social/linkedin.png",
        ("https://www.linkedin.com/in/nijel", _("LinkedIn")),
        ("https://www.linkedin.com/company/weblate", _("LinkedIn for Weblate")),
    ),
    (
        "blog/share/bluesky.svg",
        ("https://bsky.app/profile/cihar.com", _("Bluesky")),
        ("https://bsky.app/profile/weblate.org", _("Bluesky for Weblate")),
    ),
    (
        "blog/share/x.svg",
        ("https://x.com/mcihar", _("X")),
        ("https://x.com/WeblateOrg", _("X for Weblate")),
    ),
    (
        "website/social/github.png",
        ("https://github.com/nijel", _("GitHub")),
        ("https://github.com/WeblateOrg", _("GitHub for Weblate")),
    ),
)

FOLLOW_LINKS = {
    "sidebar": BLOG_LINKS
    + tuple(
        (url, label, icon)
        for icon, personal, weblate in PROFILE_LINKS
        for url, label in (personal, weblate)
    ),
    "personal": tuple((url, label, icon) for icon, (url, label), _ in PROFILE_LINKS),
    "weblate": tuple(
        (url, label, icon) for icon, (_, label), (url, _) in PROFILE_LINKS
    ),
}


def site_context(request):
    site = settings.CIHAR_SITE
    return {
        "current_year": timezone.localdate().year,
        "site_base_template": f"{site}/base.html",
        "follow_links": FOLLOW_LINKS,
    }
