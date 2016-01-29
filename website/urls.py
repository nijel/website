# -*- coding: UTF-8 -*-
from django.conf.urls import patterns, include, url
from django.utils.translation import ugettext as _, ugettext_lazy
from django.views.generic import RedirectView
from software.views import WebTemplateView

import django.views.static
import software.views

from django.contrib import admin
admin.autodiscover()

urlpatterns = [
    # Example:
    # (r'^website/', include('website.foo.urls')),

    url(r'^$', WebTemplateView.as_view(template_name='index.html', page_title=ugettext_lazy('cihar.com'))),
    url(r'^license/$', WebTemplateView.as_view(template_name='license.html', page_title=ugettext_lazy('License'))),
    url(r'^search/$', WebTemplateView.as_view(template_name='search.html', page_title=ugettext_lazy('Search'))),
    url(r'^donate/$', WebTemplateView.as_view(template_name='donate_page.html', page_title=ugettext_lazy('Donate'))),
    url(r'^donate/thanks/$', WebTemplateView.as_view(template_name='donate_thanks.html', page_title=ugettext_lazy('Thanks for donation'))),
    url(r'^contact/$', WebTemplateView.as_view(template_name='contact.html', page_title=ugettext_lazy('Contact'))),

    url(r'^software/$', software.views.index),

    url(r'^software/(?P<software>[a-z_-]*)/$', software.views.page),
    url(r'^software/(?P<software>[a-z_-]*)/screenshots/$', software.views.screenshots),

    url(r'^publications/$', WebTemplateView.as_view(template_name='publications/index.html', page_title=ugettext_lazy('Publications'))),
    url(r'^publications/debian/$', WebTemplateView.as_view(template_name='publications/debian/index.html', page_title=u'Balíčky pro Debian')),
    url(r'^publications/debian/01-uvod.html$', WebTemplateView.as_view(template_name='publications/debian/01-uvod.html', page_title=u'Balíčky pro Debian - 1. Úvod')),
    url(r'^publications/debian/02-control.html$', WebTemplateView.as_view(template_name='publications/debian/02-control.html', page_title=u'Balíčky pro Debian - 2. Popisy balíčků')),
    url(r'^publications/debian/03-copyright-changelog.html$', WebTemplateView.as_view(template_name='publications/debian/03-copyright-changelog.html', page_title=u'Balíčky pro Debian - 3. Další informace v balíčku')),
    url(r'^publications/debian/04-rules.html$', WebTemplateView.as_view(template_name='publications/debian/04-rules.html', page_title=u'Balíčky pro Debian - 4. Kompilace balíčku a náš první balíček')),
    url(r'^publications/debian/05-debhelper.html$', WebTemplateView.as_view(template_name='publications/debian/05-debhelper.html', page_title=u'Balíčky pro Debian - 5. Debhelper a ti druzí')),
    url(r'^publications/debian/06-install.html$', WebTemplateView.as_view(template_name='publications/debian/06-install.html', page_title=u'Balíčky pro Debian - 6. Instalace souborů')),
    url(r'^publications/debian/07-postinst.html$', WebTemplateView.as_view(template_name='publications/debian/07-postinst.html', page_title=u'Balíčky pro Debian - 7. Skriptíky a debconf')),
    url(r'^publications/debian/08-patche.html$', WebTemplateView.as_view(template_name='publications/debian/08-patche.html', page_title=u'Balíčky pro Debian - 8. Záplaty a uchovávání zdrojového balíčku')),
    url(r'^publications/debian/09-nastroje.html$', WebTemplateView.as_view(template_name='publications/debian/09-nastroje.html', page_title=u'Balíčky pro Debian - 9. Užitečné nástroje')),
    url(r'^publications/debian/10-specialni.html$', WebTemplateView.as_view(template_name='publications/debian/10-specialni.html', page_title=u'Balíčky pro Debian - 10. Speciální balíčky')),
    url(r'^publications/debian/11-distribuce.html$', WebTemplateView.as_view(template_name='publications/debian/11-distribuce.html', page_title=u'Balíčky pro Debian - 11. Distribuce jako taková')),
    url(r'^publications/debian/12-zaver.html$', WebTemplateView.as_view(template_name='publications/debian/12-zaver.html', page_title=u'Balíčky pro Debian - 12. Závěr, aneb co se jinam nevešlo')),

    url(r'^publications/linuxsoft/$', WebTemplateView.as_view(template_name='publications/linuxsoft/index.html', page_title=u'Články na Linuxsoft.cz')),
    url(r'^publications/linuxsoft/phpmyadmin-1-instalace.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-1-instalace.html', page_title=u'phpMyAdmin (1.) - instalace')),
    url(r'^publications/linuxsoft/phpmyadmin-2-zakladni-pouzivani.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-2-zakladni-pouzivani.html', page_title=u'phpMyAdmin (2.) - základní používání')),
    url(r'^publications/linuxsoft/phpmyadmin-3-konfigurace-rozsirenych-funkci.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-3-konfigurace-rozsirenych-funkci.html', page_title=u'phpMyAdmin (3.) - konfigurace rozšířených funkcí')),
    url(r'^publications/linuxsoft/phpmyadmin-4-relace.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-4-relace.html', page_title=u'phpMyAdmin (4.) - relace')),
    url(r'^publications/linuxsoft/phpmyadmin-5-vystup-relaci.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-5-vystup-relaci.html', page_title=u'phpMyAdmin (5.) - výstup relací')),
    url(r'^publications/linuxsoft/phpmyadmin-6-mime-transformace.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-6-mime-transformace.html', page_title=u'phpMyAdmin (6.) - MIME transformace')),
    url(r'^publications/linuxsoft/phpmyadmin-7-upravy-vzhledu.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-7-upravy-vzhledu.html', page_title=u'phpMyAdmin (7.) - Úpravy vzhledu')),
    url(r'^publications/linuxsoft/phpmyadmin-8-tipy-a-triky.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-8-tipy-a-triky.html', page_title=u'phpMyAdmin (8.) - Tipy a triky')),
    url(r'^publications/linuxsoft/lighttpd-lehky-webserver.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/lighttpd-lehky-webserver.html', page_title=u'Lighttpd - lehký webserver')),
    url(r'^publications/linuxsoft/munin-monitorovani-serveru.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/munin-monitorovani-serveru.html', page_title=u'Munin - monitorování serverů')),
    url(r'^publications/linuxsoft/prechod-na-softwarovy-raid-1-snadno-a-rychle.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/prechod-na-softwarovy-raid-1-snadno-a-rychle.html', page_title=u'Přechod na softwarový RAID 1 snadno a rychle')),

    url(r'^publications/misc/$', WebTemplateView.as_view(template_name='publications/misc/index.html', page_title=ugettext_lazy('Various articles'))),
    url(r'^publications/misc/debian-repository-howto/$', WebTemplateView.as_view(template_name='publications/misc/debian-repository-howto.html', page_title=ugettext_lazy('Debian repository howto'))),
    url(r'^publications/misc/mobilni-telefony/$', WebTemplateView.as_view(template_name='publications/misc/mobilni-telefony.html', page_title=u'Mobilní telefony v Linuxu')),
    url(r'^publications/misc/alcatel-501-tricks/$', WebTemplateView.as_view(template_name='publications/misc/alcatel-501-tricks.html', page_title=ugettext_lazy('Tricks for Alcatel 501'))),
    url(r'^publications/misc/alcatel-501-service-menu/$', WebTemplateView.as_view(template_name='publications/misc/alcatel-501-service-menu.html', page_title=ugettext_lazy('Service menu in Alcatel 501'))),
    url(r'^publications/misc/phpmyadmin-state-future/$', WebTemplateView.as_view(template_name='publications/misc/phpmyadmin-state-future.html', page_title=ugettext_lazy('State and future of phpMyAdmin'))),
    url(r'^publications/reviews/expert-python-programming/$', WebTemplateView.as_view(template_name='publications/reviews/expert-python-programming.html', page_title=ugettext_lazy('Expert Python Programming review'))),


    url(r'^talks/$', WebTemplateView.as_view(template_name='talks/index.html', page_title=ugettext_lazy('Talks'))),
    url(r'^talks/2006/$', WebTemplateView.as_view(template_name='talks/index-2006.html', page_title=ugettext_lazy('Talks 2006'))),
    url(r'^talks/2006/linuxalt/$', WebTemplateView.as_view(template_name='talks/linuxalt-2006.html', page_title=ugettext_lazy('Mobile phones in Linux - LinuxAlt 2006'))),
    url(r'^talks/2012/$', WebTemplateView.as_view(template_name='talks/index-2012.html', page_title=ugettext_lazy('Talks 2012'))),
    url(r'^talks/2012/osc-weblate/$', WebTemplateView.as_view(template_name='talks/osc-weblate-2012.html', page_title=ugettext_lazy('Online translating using Weblate - openSUSE Conference 2012'))),

    url(r'^talks/2013/$', WebTemplateView.as_view(template_name='talks/index-2013.html', page_title=ugettext_lazy('Talks 2013'))),
    url(r'^talks/2013/python/$', WebTemplateView.as_view(template_name='talks/python-2013.html', page_title=ugettext_lazy('Python training at SUSE'))),

    url(r'^talks/2016/$', WebTemplateView.as_view(template_name='talks/index-2016.html', page_title=ugettext_lazy('Talks 2016'))),
    url(r'^talks/2016/fosdem-weblate/$', WebTemplateView.as_view(template_name='talks/fosdem-weblate-2016.html', page_title=ugettext_lazy('Continuous translation with Weblate - FOSDEM 2016 (English)'))),

    url(r'^TCDJTCJVDANCF.html$', WebTemplateView.as_view(template_name='TCDJTCJVDANCF.html', page_title='TCDJTCJVDANCF')),

    url(r'^admin/doc/', include('django.contrib.admindocs.urls')),
    url(r'^admin/', include(admin.site.urls)),
    url(r'^media/(?P<path>.*)$', django.views.static.serve,
        {'document_root': './media'}),

    url(r'^software/ukolovnik/demo/$', RedirectView.as_view(url='http://ukolovnik.cihar.com/')),
    url(r'^slovnik-debian/$', RedirectView.as_view(url='/software/slovnik/')),
    url(r'^thing/.*$', RedirectView.as_view(url='/donate/')),
]
