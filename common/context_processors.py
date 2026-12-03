from django.conf import settings
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

BLOG_FEEDS = (
    ("https://blog.cihar.com/rss.xml", _("Blog RSS feed")),
    ("https://blog.cihar.com/atom.xml", _("Blog Atom feed")),
)

PROFILE_LINKS = (
    (
        "blog/share/mastodon.svg",
        _("Mastodon"),
        "https://mastodon.social/@nijel",
        "https://fosstodon.org/@weblate",
    ),
    (
        "website/social/linkedin.png",
        _("LinkedIn"),
        "https://www.linkedin.com/in/nijel",
        "https://www.linkedin.com/company/weblate",
    ),
    (
        "blog/share/bluesky.svg",
        _("Bluesky"),
        "https://bsky.app/profile/cihar.com",
        "https://bsky.app/profile/weblate.org",
    ),
    (
        "blog/share/x.svg",
        _("X"),
        "https://x.com/mcihar",
        "https://x.com/WeblateOrg",
    ),
    (
        "website/social/github.png",
        _("GitHub"),
        "https://github.com/nijel",
        "https://github.com/WeblateOrg",
    ),
)

FOLLOW_LINKS = {
    "blog_feeds": BLOG_FEEDS,
    "personal": tuple((url, label, icon) for icon, label, url, _ in PROFILE_LINKS),
    "weblate": tuple((url, label, icon) for icon, label, _, url in PROFILE_LINKS),
}


def site_context(request):
    site = settings.CIHAR_SITE
    return {
        "current_year": timezone.localdate().year,
        "site_base_template": f"{site}/base.html",
        "follow_links": FOLLOW_LINKS,
    }
