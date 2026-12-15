# -*- coding: UTF-8 -*-
from django.urls import path, re_path
from django.conf import settings
from django.http import HttpRequest, HttpResponse
from django.utils.translation import gettext_lazy
from django.views.generic import RedirectView
from django.views.static import serve
from website.software.views import WebTemplateView

from common import urls as common_urls
from website.redirects import urlpatterns as legacy_redirects
from website.software import views

from django.contrib import admin

handler403 = common_urls.permission_denied
handler404 = common_urls.page_not_found
handler500 = common_urls.server_error

PUBLIC_KEY_FILES = {
    "gpg-migration-2009.txt": "text/plain; charset=utf-8",
    "michal-cihar.gpg": "application/octet-stream",
    "michal-cihar.id_ed25519.pub": "application/octet-stream",
    "michal-cihar.id_rsa.pub": "application/octet-stream",
}


def public_key(request: HttpRequest, asset: str) -> HttpResponse:
    root = settings.BASE_DIR / "website" / "static" / "website"
    response = serve(request, asset, document_root=root)
    if response.streaming:
        response["Content-Type"] = PUBLIC_KEY_FILES[asset]
    return response


urlpatterns = [
    *legacy_redirects,
    *common_urls.urlpatterns,
    path("index.html", RedirectView.as_view(url="/", query_string=True)),
    *(path(filename, public_key, {"asset": filename}) for filename in PUBLIC_KEY_FILES),
    path(".well-known/<path:asset>", common_urls.well_known),
    # Example:
    # (r'^website/', include('website.foo.urls')),
    path(
        "",
        WebTemplateView.as_view(
            template_name="website/index.html", page_title=gettext_lazy("cihar.com")
        ),
    ),
    path(
        "license/",
        WebTemplateView.as_view(
            template_name="common/license.html", page_title=gettext_lazy("License")
        ),
    ),
    path(
        "donate/",
        WebTemplateView.as_view(
            template_name="website/donate_page.html", page_title=gettext_lazy("Donate")
        ),
    ),
    path(
        "donate/thanks/",
        WebTemplateView.as_view(
            template_name="website/donate_thanks.html",
            page_title=gettext_lazy("Thanks for donation"),
        ),
    ),
    path(
        "contact/",
        WebTemplateView.as_view(
            template_name="website/contact.html", page_title=gettext_lazy("Contact")
        ),
    ),
    path("software/", views.index),
    re_path(r"^software/(?P<software>[a-z_-]*)/$", views.page),
    re_path(r"^software/(?P<software>[a-z_-]*)/screenshots/$", views.screenshots),
    path(
        "publications/",
        WebTemplateView.as_view(
            template_name="website/publications/index.html",
            page_title=gettext_lazy("Publications"),
        ),
    ),
    path(
        "publications/debian/",
        WebTemplateView.as_view(
            template_name="website/publications/debian/index.html",
            page_title="Balíčky pro Debian",
        ),
    ),
    re_path(
        r"^publications/debian/01-uvod.html$",
        WebTemplateView.as_view(
            template_name="website/publications/debian/01-uvod.html",
            page_title="Balíčky pro Debian - 1. Úvod",
        ),
    ),
    re_path(
        r"^publications/debian/02-control.html$",
        WebTemplateView.as_view(
            template_name="website/publications/debian/02-control.html",
            page_title="Balíčky pro Debian - 2. Popisy balíčků",
        ),
    ),
    re_path(
        r"^publications/debian/03-copyright-changelog.html$",
        WebTemplateView.as_view(
            template_name="website/publications/debian/03-copyright-changelog.html",
            page_title="Balíčky pro Debian - 3. Další informace v balíčku",
        ),
    ),
    re_path(
        r"^publications/debian/04-rules.html$",
        WebTemplateView.as_view(
            template_name="website/publications/debian/04-rules.html",
            page_title="Balíčky pro Debian - 4. Kompilace balíčku a náš první balíček",
        ),
    ),
    re_path(
        r"^publications/debian/05-debhelper.html$",
        WebTemplateView.as_view(
            template_name="website/publications/debian/05-debhelper.html",
            page_title="Balíčky pro Debian - 5. Debhelper a ti druzí",
        ),
    ),
    re_path(
        r"^publications/debian/06-install.html$",
        WebTemplateView.as_view(
            template_name="website/publications/debian/06-install.html",
            page_title="Balíčky pro Debian - 6. Instalace souborů",
        ),
    ),
    re_path(
        r"^publications/debian/07-postinst.html$",
        WebTemplateView.as_view(
            template_name="website/publications/debian/07-postinst.html",
            page_title="Balíčky pro Debian - 7. Skriptíky a debconf",
        ),
    ),
    re_path(
        r"^publications/debian/08-patche.html$",
        WebTemplateView.as_view(
            template_name="website/publications/debian/08-patche.html",
            page_title="Balíčky pro Debian - 8. Záplaty a uchovávání zdrojového balíčku",
        ),
    ),
    re_path(
        r"^publications/debian/09-nastroje.html$",
        WebTemplateView.as_view(
            template_name="website/publications/debian/09-nastroje.html",
            page_title="Balíčky pro Debian - 9. Užitečné nástroje",
        ),
    ),
    re_path(
        r"^publications/debian/10-specialni.html$",
        WebTemplateView.as_view(
            template_name="website/publications/debian/10-specialni.html",
            page_title="Balíčky pro Debian - 10. Speciální balíčky",
        ),
    ),
    re_path(
        r"^publications/debian/11-distribuce.html$",
        WebTemplateView.as_view(
            template_name="website/publications/debian/11-distribuce.html",
            page_title="Balíčky pro Debian - 11. Distribuce jako taková",
        ),
    ),
    re_path(
        r"^publications/debian/12-zaver.html$",
        WebTemplateView.as_view(
            template_name="website/publications/debian/12-zaver.html",
            page_title="Balíčky pro Debian - 12. Závěr, aneb co se jinam nevešlo",
        ),
    ),
    path(
        "publications/linuxsoft/",
        WebTemplateView.as_view(
            template_name="website/publications/linuxsoft/index.html",
            page_title="Články na Linuxsoft.cz",
        ),
    ),
    re_path(
        r"^publications/linuxsoft/phpmyadmin-1-instalace.html$",
        WebTemplateView.as_view(
            template_name="website/publications/linuxsoft/phpmyadmin-1-instalace.html",
            page_title="phpMyAdmin (1.) - instalace",
        ),
    ),
    re_path(
        r"^publications/linuxsoft/phpmyadmin-2-zakladni-pouzivani.html$",
        WebTemplateView.as_view(
            template_name="website/publications/linuxsoft/phpmyadmin-2-zakladni-pouzivani.html",
            page_title="phpMyAdmin (2.) - základní používání",
        ),
    ),
    re_path(
        r"^publications/linuxsoft/phpmyadmin-3-konfigurace-rozsirenych-funkci.html$",
        WebTemplateView.as_view(
            template_name="website/publications/linuxsoft/phpmyadmin-3-konfigurace-rozsirenych-funkci.html",
            page_title="phpMyAdmin (3.) - konfigurace rozšířených funkcí",
        ),
    ),
    re_path(
        r"^publications/linuxsoft/phpmyadmin-4-relace.html$",
        WebTemplateView.as_view(
            template_name="website/publications/linuxsoft/phpmyadmin-4-relace.html",
            page_title="phpMyAdmin (4.) - relace",
        ),
    ),
    re_path(
        r"^publications/linuxsoft/phpmyadmin-5-vystup-relaci.html$",
        WebTemplateView.as_view(
            template_name="website/publications/linuxsoft/phpmyadmin-5-vystup-relaci.html",
            page_title="phpMyAdmin (5.) - výstup relací",
        ),
    ),
    re_path(
        r"^publications/linuxsoft/phpmyadmin-6-mime-transformace.html$",
        WebTemplateView.as_view(
            template_name="website/publications/linuxsoft/phpmyadmin-6-mime-transformace.html",
            page_title="phpMyAdmin (6.) - MIME transformace",
        ),
    ),
    re_path(
        r"^publications/linuxsoft/phpmyadmin-7-upravy-vzhledu.html$",
        WebTemplateView.as_view(
            template_name="website/publications/linuxsoft/phpmyadmin-7-upravy-vzhledu.html",
            page_title="phpMyAdmin (7.) - Úpravy vzhledu",
        ),
    ),
    re_path(
        r"^publications/linuxsoft/phpmyadmin-8-tipy-a-triky.html$",
        WebTemplateView.as_view(
            template_name="website/publications/linuxsoft/phpmyadmin-8-tipy-a-triky.html",
            page_title="phpMyAdmin (8.) - Tipy a triky",
        ),
    ),
    re_path(
        r"^publications/linuxsoft/lighttpd-lehky-webserver.html$",
        WebTemplateView.as_view(
            template_name="website/publications/linuxsoft/lighttpd-lehky-webserver.html",
            page_title="Lighttpd - lehký webserver",
        ),
    ),
    re_path(
        r"^publications/linuxsoft/munin-monitorovani-serveru.html$",
        WebTemplateView.as_view(
            template_name="website/publications/linuxsoft/munin-monitorovani-serveru.html",
            page_title="Munin - monitorování serverů",
        ),
    ),
    re_path(
        r"^publications/linuxsoft/prechod-na-softwarovy-raid-1-snadno-a-rychle.html$",
        WebTemplateView.as_view(
            template_name="website/publications/linuxsoft/prechod-na-softwarovy-raid-1-snadno-a-rychle.html",
            page_title="Přechod na softwarový RAID 1 snadno a rychle",
        ),
    ),
    path(
        "publications/misc/",
        WebTemplateView.as_view(
            template_name="website/publications/misc/index.html",
            page_title=gettext_lazy("Various articles"),
        ),
    ),
    path(
        "publications/misc/debian-repository-howto/",
        WebTemplateView.as_view(
            template_name="website/publications/misc/debian-repository-howto.html",
            page_title=gettext_lazy("Debian repository howto"),
        ),
    ),
    path(
        "publications/misc/mobilni-telefony/",
        WebTemplateView.as_view(
            template_name="website/publications/misc/mobilni-telefony.html",
            page_title="Mobilní telefony v Linuxu",
        ),
    ),
    path(
        "publications/misc/alcatel-501-tricks/",
        WebTemplateView.as_view(
            template_name="website/publications/misc/alcatel-501-tricks.html",
            page_title=gettext_lazy("Tricks for Alcatel 501"),
        ),
    ),
    path(
        "publications/misc/alcatel-501-service-menu/",
        WebTemplateView.as_view(
            template_name="website/publications/misc/alcatel-501-service-menu.html",
            page_title=gettext_lazy("Service menu in Alcatel 501"),
        ),
    ),
    path(
        "publications/misc/phpmyadmin-state-future/",
        WebTemplateView.as_view(
            template_name="website/publications/misc/phpmyadmin-state-future.html",
            page_title=gettext_lazy("State and future of phpMyAdmin"),
        ),
    ),
    path(
        "publications/misc/weblate/",
        WebTemplateView.as_view(
            template_name="website/publications/misc/weblate.html",
            page_title=gettext_lazy("Překládejte online pomocí Weblate"),
        ),
    ),
    path(
        "publications/reviews/expert-python-programming/",
        WebTemplateView.as_view(
            template_name="website/publications/reviews/expert-python-programming.html",
            page_title=gettext_lazy("Expert Python Programming review"),
        ),
    ),
    path(
        "talks/",
        WebTemplateView.as_view(
            template_name="website/talks/index.html", page_title=gettext_lazy("Talks")
        ),
    ),
    path(
        "talks/2006/",
        WebTemplateView.as_view(
            template_name="website/talks/index-2006.html",
            page_title=gettext_lazy("Talks 2006"),
        ),
    ),
    path(
        "talks/2006/linuxalt/",
        WebTemplateView.as_view(
            template_name="website/talks/linuxalt-2006.html",
            page_title=gettext_lazy("Mobile phones in Linux - LinuxAlt 2006"),
        ),
    ),
    path(
        "talks/2012/",
        WebTemplateView.as_view(
            template_name="website/talks/index-2012.html",
            page_title=gettext_lazy("Talks 2012"),
        ),
    ),
    path(
        "talks/2012/osc-weblate/",
        WebTemplateView.as_view(
            template_name="website/talks/osc-weblate-2012.html",
            page_title=gettext_lazy(
                "Online translating using Weblate - openSUSE Conference 2012"
            ),
        ),
    ),
    path(
        "talks/2013/",
        WebTemplateView.as_view(
            template_name="website/talks/index-2013.html",
            page_title=gettext_lazy("Talks 2013"),
        ),
    ),
    path(
        "talks/2013/python/",
        WebTemplateView.as_view(
            template_name="website/talks/python-2013.html",
            page_title=gettext_lazy("Python training at SUSE"),
        ),
    ),
    path(
        "talks/2016/",
        WebTemplateView.as_view(
            template_name="website/talks/index-2016.html",
            page_title=gettext_lazy("Talks 2016"),
        ),
    ),
    path(
        "talks/2016/fosdem-weblate/",
        WebTemplateView.as_view(
            template_name="website/talks/fosdem-weblate-2016.html",
            page_title=gettext_lazy(
                "Continuous translation with Weblate - FOSDEM 2016 (English)"
            ),
        ),
    ),
    re_path(
        r"^TCDJTCJVDANCF.html$",
        WebTemplateView.as_view(
            template_name="website/TCDJTCJVDANCF.html", page_title="TCDJTCJVDANCF"
        ),
    ),
    path("admin/", admin.site.urls),
    path("software/ukolovnik/demo/", RedirectView.as_view(url="/software/ukolovnik/")),
    path("slovnik-debian/", RedirectView.as_view(url="/software/slovnik/")),
    re_path(r"^thing/.*$", RedirectView.as_view(url="/donate/")),
]
