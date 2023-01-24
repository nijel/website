# -*- coding: UTF-8 -*-
from django.urls import include, re_path, path
from django.utils.translation import gettext_lazy
from django.views.generic import RedirectView
from software.views import WebTemplateView

import django.views.static
import software.views

from django.contrib import admin
admin.autodiscover()

urlpatterns = [
    # Example:
    # (r'^website/', include('website.foo.urls')),

    re_path(r'^$', WebTemplateView.as_view(template_name='index.html', page_title=gettext_lazy('cihar.com'))),
    re_path(r'^license/$', WebTemplateView.as_view(template_name='license.html', page_title=gettext_lazy('License'))),
    re_path(r'^search/$', WebTemplateView.as_view(template_name='search.html', page_title=gettext_lazy('Search'))),
    re_path(r'^donate/$', WebTemplateView.as_view(template_name='donate_page.html', page_title=gettext_lazy('Donate'))),
    re_path(r'^donate/thanks/$', WebTemplateView.as_view(template_name='donate_thanks.html', page_title=gettext_lazy('Thanks for donation'))),
    re_path(r'^contact/$', WebTemplateView.as_view(template_name='contact.html', page_title=gettext_lazy('Contact'))),

    re_path(r'^software/$', software.views.index),

    re_path(r'^software/(?P<software>[a-z_-]*)/$', software.views.page),
    re_path(r'^software/(?P<software>[a-z_-]*)/screenshots/$', software.views.screenshots),

    re_path(r'^publications/$', WebTemplateView.as_view(template_name='publications/index.html', page_title=gettext_lazy('Publications'))),
    re_path(r'^publications/debian/$', WebTemplateView.as_view(template_name='publications/debian/index.html', page_title=u'Balíčky pro Debian')),
    re_path(r'^publications/debian/01-uvod.html$', WebTemplateView.as_view(template_name='publications/debian/01-uvod.html', page_title=u'Balíčky pro Debian - 1. Úvod')),
    re_path(r'^publications/debian/02-control.html$', WebTemplateView.as_view(template_name='publications/debian/02-control.html', page_title=u'Balíčky pro Debian - 2. Popisy balíčků')),
    re_path(r'^publications/debian/03-copyright-changelog.html$', WebTemplateView.as_view(template_name='publications/debian/03-copyright-changelog.html', page_title=u'Balíčky pro Debian - 3. Další informace v balíčku')),
    re_path(r'^publications/debian/04-rules.html$', WebTemplateView.as_view(template_name='publications/debian/04-rules.html', page_title=u'Balíčky pro Debian - 4. Kompilace balíčku a náš první balíček')),
    re_path(r'^publications/debian/05-debhelper.html$', WebTemplateView.as_view(template_name='publications/debian/05-debhelper.html', page_title=u'Balíčky pro Debian - 5. Debhelper a ti druzí')),
    re_path(r'^publications/debian/06-install.html$', WebTemplateView.as_view(template_name='publications/debian/06-install.html', page_title=u'Balíčky pro Debian - 6. Instalace souborů')),
    re_path(r'^publications/debian/07-postinst.html$', WebTemplateView.as_view(template_name='publications/debian/07-postinst.html', page_title=u'Balíčky pro Debian - 7. Skriptíky a debconf')),
    re_path(r'^publications/debian/08-patche.html$', WebTemplateView.as_view(template_name='publications/debian/08-patche.html', page_title=u'Balíčky pro Debian - 8. Záplaty a uchovávání zdrojového balíčku')),
    re_path(r'^publications/debian/09-nastroje.html$', WebTemplateView.as_view(template_name='publications/debian/09-nastroje.html', page_title=u'Balíčky pro Debian - 9. Užitečné nástroje')),
    re_path(r'^publications/debian/10-specialni.html$', WebTemplateView.as_view(template_name='publications/debian/10-specialni.html', page_title=u'Balíčky pro Debian - 10. Speciální balíčky')),
    re_path(r'^publications/debian/11-distribuce.html$', WebTemplateView.as_view(template_name='publications/debian/11-distribuce.html', page_title=u'Balíčky pro Debian - 11. Distribuce jako taková')),
    re_path(r'^publications/debian/12-zaver.html$', WebTemplateView.as_view(template_name='publications/debian/12-zaver.html', page_title=u'Balíčky pro Debian - 12. Závěr, aneb co se jinam nevešlo')),

    re_path(r'^publications/linuxsoft/$', WebTemplateView.as_view(template_name='publications/linuxsoft/index.html', page_title=u'Články na Linuxsoft.cz')),
    re_path(r'^publications/linuxsoft/phpmyadmin-1-instalace.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-1-instalace.html', page_title=u'phpMyAdmin (1.) - instalace')),
    re_path(r'^publications/linuxsoft/phpmyadmin-2-zakladni-pouzivani.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-2-zakladni-pouzivani.html', page_title=u'phpMyAdmin (2.) - základní používání')),
    re_path(r'^publications/linuxsoft/phpmyadmin-3-konfigurace-rozsirenych-funkci.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-3-konfigurace-rozsirenych-funkci.html', page_title=u'phpMyAdmin (3.) - konfigurace rozšířených funkcí')),
    re_path(r'^publications/linuxsoft/phpmyadmin-4-relace.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-4-relace.html', page_title=u'phpMyAdmin (4.) - relace')),
    re_path(r'^publications/linuxsoft/phpmyadmin-5-vystup-relaci.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-5-vystup-relaci.html', page_title=u'phpMyAdmin (5.) - výstup relací')),
    re_path(r'^publications/linuxsoft/phpmyadmin-6-mime-transformace.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-6-mime-transformace.html', page_title=u'phpMyAdmin (6.) - MIME transformace')),
    re_path(r'^publications/linuxsoft/phpmyadmin-7-upravy-vzhledu.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-7-upravy-vzhledu.html', page_title=u'phpMyAdmin (7.) - Úpravy vzhledu')),
    re_path(r'^publications/linuxsoft/phpmyadmin-8-tipy-a-triky.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-8-tipy-a-triky.html', page_title=u'phpMyAdmin (8.) - Tipy a triky')),
    re_path(r'^publications/linuxsoft/lighttpd-lehky-webserver.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/lighttpd-lehky-webserver.html', page_title=u'Lighttpd - lehký webserver')),
    re_path(r'^publications/linuxsoft/munin-monitorovani-serveru.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/munin-monitorovani-serveru.html', page_title=u'Munin - monitorování serverů')),
    re_path(r'^publications/linuxsoft/prechod-na-softwarovy-raid-1-snadno-a-rychle.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/prechod-na-softwarovy-raid-1-snadno-a-rychle.html', page_title=u'Přechod na softwarový RAID 1 snadno a rychle')),

    re_path(r'^publications/misc/$', WebTemplateView.as_view(template_name='publications/misc/index.html', page_title=gettext_lazy('Various articles'))),
    re_path(r'^publications/misc/debian-repository-howto/$', WebTemplateView.as_view(template_name='publications/misc/debian-repository-howto.html', page_title=gettext_lazy('Debian repository howto'))),
    re_path(r'^publications/misc/mobilni-telefony/$', WebTemplateView.as_view(template_name='publications/misc/mobilni-telefony.html', page_title=u'Mobilní telefony v Linuxu')),
    re_path(r'^publications/misc/alcatel-501-tricks/$', WebTemplateView.as_view(template_name='publications/misc/alcatel-501-tricks.html', page_title=gettext_lazy('Tricks for Alcatel 501'))),
    re_path(r'^publications/misc/alcatel-501-service-menu/$', WebTemplateView.as_view(template_name='publications/misc/alcatel-501-service-menu.html', page_title=gettext_lazy('Service menu in Alcatel 501'))),
    re_path(r'^publications/misc/phpmyadmin-state-future/$', WebTemplateView.as_view(template_name='publications/misc/phpmyadmin-state-future.html', page_title=gettext_lazy('State and future of phpMyAdmin'))),
    re_path(r'^publications/reviews/expert-python-programming/$', WebTemplateView.as_view(template_name='publications/reviews/expert-python-programming.html', page_title=gettext_lazy('Expert Python Programming review'))),


    re_path(r'^talks/$', WebTemplateView.as_view(template_name='talks/index.html', page_title=gettext_lazy('Talks'))),
    re_path(r'^talks/2006/$', WebTemplateView.as_view(template_name='talks/index-2006.html', page_title=gettext_lazy('Talks 2006'))),
    re_path(r'^talks/2006/linuxalt/$', WebTemplateView.as_view(template_name='talks/linuxalt-2006.html', page_title=gettext_lazy('Mobile phones in Linux - LinuxAlt 2006'))),
    re_path(r'^talks/2012/$', WebTemplateView.as_view(template_name='talks/index-2012.html', page_title=gettext_lazy('Talks 2012'))),
    re_path(r'^talks/2012/osc-weblate/$', WebTemplateView.as_view(template_name='talks/osc-weblate-2012.html', page_title=gettext_lazy('Online translating using Weblate - openSUSE Conference 2012'))),

    re_path(r'^talks/2013/$', WebTemplateView.as_view(template_name='talks/index-2013.html', page_title=gettext_lazy('Talks 2013'))),
    re_path(r'^talks/2013/python/$', WebTemplateView.as_view(template_name='talks/python-2013.html', page_title=gettext_lazy('Python training at SUSE'))),

    re_path(r'^talks/2016/$', WebTemplateView.as_view(template_name='talks/index-2016.html', page_title=gettext_lazy('Talks 2016'))),
    re_path(r'^talks/2016/fosdem-weblate/$', WebTemplateView.as_view(template_name='talks/fosdem-weblate-2016.html', page_title=gettext_lazy('Continuous translation with Weblate - FOSDEM 2016 (English)'))),

    re_path(r'^TCDJTCJVDANCF.html$', WebTemplateView.as_view(template_name='TCDJTCJVDANCF.html', page_title='TCDJTCJVDANCF')),

    path("admin/", admin.site.urls),
    re_path(r'^media/(?P<path>.*)$', django.views.static.serve,
        {'document_root': './media'}),

    re_path(r'^software/ukolovnik/demo/$', RedirectView.as_view(url='/software/ukolovnik/')),
    re_path(r'^slovnik-debian/$', RedirectView.as_view(url='/software/slovnik/')),
    re_path(r'^thing/.*$', RedirectView.as_view(url='/donate/')),
]
