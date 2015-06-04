# -*- coding: UTF-8 -*-
from django.conf.urls import patterns, include, url
from django.utils.translation import ugettext as _, ugettext_lazy
from django.views.generic import RedirectView
from software.views import WebTemplateView

from django.contrib import admin
admin.autodiscover()

urlpatterns = patterns('',
    # Example:
    # (r'^website/', include('website.foo.urls')),

    (r'^$', WebTemplateView.as_view(template_name='index.html', page_title=ugettext_lazy('cihar.com'))),
    (r'^license/$', WebTemplateView.as_view(template_name='license.html', page_title=ugettext_lazy('License'))),
    (r'^search/$', WebTemplateView.as_view(template_name='search.html', page_title=ugettext_lazy('Search'))),
    (r'^donate/$', WebTemplateView.as_view(template_name='donate_page.html', page_title=ugettext_lazy('Donate'))),
    (r'^donate/thanks/$', WebTemplateView.as_view(template_name='donate_thanks.html', page_title=ugettext_lazy('Thanks for donation'))),
    (r'^contact/$', WebTemplateView.as_view(template_name='contact.html', page_title=ugettext_lazy('Contact'))),

    (r'^software/$', 'software.views.index'),

    (r'^software/(?P<software>[a-z_-]*)/$', 'software.views.page'),
    (r'^software/(?P<software>[a-z_-]*)/screenshots/$', 'software.views.screenshots'),

    (r'^publications/$', WebTemplateView.as_view(template_name='publications/index.html', page_title=ugettext_lazy('Publications'))),
    (r'^publications/debian/$', WebTemplateView.as_view(template_name='publications/debian/index.html', page_title=u'Balíčky pro Debian')),
    (r'^publications/debian/01-uvod.html$', WebTemplateView.as_view(template_name='publications/debian/01-uvod.html', page_title=u'Balíčky pro Debian - 1. Úvod')),
    (r'^publications/debian/02-control.html$', WebTemplateView.as_view(template_name='publications/debian/02-control.html', page_title=u'Balíčky pro Debian - 2. Popisy balíčků')),
    (r'^publications/debian/03-copyright-changelog.html$', WebTemplateView.as_view(template_name='publications/debian/03-copyright-changelog.html', page_title=u'Balíčky pro Debian - 3. Další informace v balíčku')),
    (r'^publications/debian/04-rules.html$', WebTemplateView.as_view(template_name='publications/debian/04-rules.html', page_title=u'Balíčky pro Debian - 4. Kompilace balíčku a náš první balíček')),
    (r'^publications/debian/05-debhelper.html$', WebTemplateView.as_view(template_name='publications/debian/05-debhelper.html', page_title=u'Balíčky pro Debian - 5. Debhelper a ti druzí')),
    (r'^publications/debian/06-install.html$', WebTemplateView.as_view(template_name='publications/debian/06-install.html', page_title=u'Balíčky pro Debian - 6. Instalace souborů')),
    (r'^publications/debian/07-postinst.html$', WebTemplateView.as_view(template_name='publications/debian/07-postinst.html', page_title=u'Balíčky pro Debian - 7. Skriptíky a debconf')),
    (r'^publications/debian/08-patche.html$', WebTemplateView.as_view(template_name='publications/debian/08-patche.html', page_title=u'Balíčky pro Debian - 8. Záplaty a uchovávání zdrojového balíčku')),
    (r'^publications/debian/09-nastroje.html$', WebTemplateView.as_view(template_name='publications/debian/09-nastroje.html', page_title=u'Balíčky pro Debian - 9. Užitečné nástroje')),
    (r'^publications/debian/10-specialni.html$', WebTemplateView.as_view(template_name='publications/debian/10-specialni.html', page_title=u'Balíčky pro Debian - 10. Speciální balíčky')),
    (r'^publications/debian/11-distribuce.html$', WebTemplateView.as_view(template_name='publications/debian/11-distribuce.html', page_title=u'Balíčky pro Debian - 11. Distribuce jako taková')),
    (r'^publications/debian/12-zaver.html$', WebTemplateView.as_view(template_name='publications/debian/12-zaver.html', page_title=u'Balíčky pro Debian - 12. Závěr, aneb co se jinam nevešlo')),

    (r'^publications/linuxsoft/$', WebTemplateView.as_view(template_name='publications/linuxsoft/index.html', page_title=u'Články na Linuxsoft.cz')),
    (r'^publications/linuxsoft/phpmyadmin-1-instalace.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-1-instalace.html', page_title=u'phpMyAdmin (1.) - instalace')),
    (r'^publications/linuxsoft/phpmyadmin-2-zakladni-pouzivani.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-2-zakladni-pouzivani.html', page_title=u'phpMyAdmin (2.) - základní používání')),
    (r'^publications/linuxsoft/phpmyadmin-3-konfigurace-rozsirenych-funkci.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-3-konfigurace-rozsirenych-funkci.html', page_title=u'phpMyAdmin (3.) - konfigurace rozšířených funkcí')),
    (r'^publications/linuxsoft/phpmyadmin-4-relace.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-4-relace.html', page_title=u'phpMyAdmin (4.) - relace')),
    (r'^publications/linuxsoft/phpmyadmin-5-vystup-relaci.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-5-vystup-relaci.html', page_title=u'phpMyAdmin (5.) - výstup relací')),
    (r'^publications/linuxsoft/phpmyadmin-6-mime-transformace.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-6-mime-transformace.html', page_title=u'phpMyAdmin (6.) - MIME transformace')),
    (r'^publications/linuxsoft/phpmyadmin-7-upravy-vzhledu.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-7-upravy-vzhledu.html', page_title=u'phpMyAdmin (7.) - Úpravy vzhledu')),
    (r'^publications/linuxsoft/phpmyadmin-8-tipy-a-triky.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/phpmyadmin-8-tipy-a-triky.html', page_title=u'phpMyAdmin (8.) - Tipy a triky')),
    (r'^publications/linuxsoft/lighttpd-lehky-webserver.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/lighttpd-lehky-webserver.html', page_title=u'Lighttpd - lehký webserver')),
    (r'^publications/linuxsoft/munin-monitorovani-serveru.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/munin-monitorovani-serveru.html', page_title=u'Munin - monitorování serverů')),
    (r'^publications/linuxsoft/prechod-na-softwarovy-raid-1-snadno-a-rychle.html$', WebTemplateView.as_view(template_name='publications/linuxsoft/prechod-na-softwarovy-raid-1-snadno-a-rychle.html', page_title=u'Přechod na softwarový RAID 1 snadno a rychle')),

    (r'^publications/misc/$', WebTemplateView.as_view(template_name='publications/misc/index.html', page_title=ugettext_lazy('Various articles'))),
    (r'^publications/misc/debian-repository-howto/$', WebTemplateView.as_view(template_name='publications/misc/debian-repository-howto.html', page_title=ugettext_lazy('Debian repository howto'))),
    (r'^publications/misc/mobilni-telefony/$', WebTemplateView.as_view(template_name='publications/misc/mobilni-telefony.html', page_title=u'Mobilní telefony v Linuxu')),
    (r'^publications/misc/alcatel-501-tricks/$', WebTemplateView.as_view(template_name='publications/misc/alcatel-501-tricks.html', page_title=ugettext_lazy('Tricks for Alcatel 501'))),
    (r'^publications/misc/alcatel-501-service-menu/$', WebTemplateView.as_view(template_name='publications/misc/alcatel-501-service-menu.html', page_title=ugettext_lazy('Service menu in Alcatel 501'))),
    (r'^publications/misc/phpmyadmin-state-future/$', WebTemplateView.as_view(template_name='publications/misc/phpmyadmin-state-future.html', page_title=ugettext_lazy('State and future of phpMyAdmin'))),
    (r'^publications/reviews/expert-python-programming/$', WebTemplateView.as_view(template_name='publications/reviews/expert-python-programming.html', page_title=ugettext_lazy('Expert Python Programming review'))),


    (r'^talks/$', WebTemplateView.as_view(template_name='talks/index.html', page_title=ugettext_lazy('Talks'))),
    (r'^talks/2006/$', WebTemplateView.as_view(template_name='talks/index-2006.html', page_title=ugettext_lazy('Talks 2006'))),
    (r'^talks/2006/linuxalt/$', WebTemplateView.as_view(template_name='talks/linuxalt-2006.html', page_title=ugettext_lazy('Mobile phones in Linux - LinuxAlt 2006'))),
    (r'^talks/2012/$', WebTemplateView.as_view(template_name='talks/index-2012.html', page_title=ugettext_lazy('Talks 2012'))),
    (r'^talks/2012/osc-weblate/$', WebTemplateView.as_view(template_name='talks/osc-weblate-2012.html', page_title=ugettext_lazy('Online translating using Weblate - openSUSE Conference 2012'))),

    (r'^talks/2013/$', WebTemplateView.as_view(template_name='talks/index-2013.html', page_title=ugettext_lazy('Talks 2013'))),
    (r'^talks/2013/python/$', WebTemplateView.as_view(template_name='talks/python-2013.html', page_title=ugettext_lazy('Python training at SUSE'))),

    (r'^TCDJTCJVDANCF.html$', WebTemplateView.as_view(template_name='TCDJTCJVDANCF.html', page_title='TCDJTCJVDANCF')),

    (r'^admin/doc/', include('django.contrib.admindocs.urls')),
    (r'^admin/', include(admin.site.urls)),
    (r'^media/(?P<path>.*)$', 'django.views.static.serve',
        {'document_root': './media'}),

    (r'^software/ukolovnik/demo/$', RedirectView.as_view(url='http://ukolovnik.cihar.com/')),
    (r'^slovnik-debian/$', RedirectView.as_view(url='/software/slovnik/')),
    (r'^thing/.*$', RedirectView.as_view(url='/donate/')),
)
