from django.conf import settings
from django.utils import timezone


def site_context(request):
    site = settings.CIHAR_SITE
    return {
        "current_year": timezone.localdate().year,
        "site_base_template": f"{site}/base.html",
        "site_donate_template": f"{site}/donate.html",
        "site_footer_template": f"{site}/footer.html",
    }
