# -*- coding: UTF-8 -*-
from django.conf.urls.defaults import *
from django.utils.translation import ugettext as _, ugettext_lazy

from django.contrib import admin
admin.autodiscover()

urlpatterns = patterns('',
    # Example:
    # (r'^website/', include('website.foo.urls')),

    (r'^$', 'django.views.generic.simple.direct_to_template', {'template': 'index.html', 'extra_context': {'title': ugettext_lazy('cihar.com')}}),
    (r'^license/$', 'django.views.generic.simple.direct_to_template', {'template': 'license.html', 'extra_context': {'title': ugettext_lazy('License')}}),
    (r'^search/$', 'django.views.generic.simple.direct_to_template', {'template': 'search.html', 'extra_context': {'title': ugettext_lazy('Search')}}),
    (r'^donate/$', 'django.views.generic.simple.direct_to_template', {'template': 'donate_page.html', 'extra_context': {'title': ugettext_lazy('Donate')}}),
    (r'^donate/thanks/$', 'django.views.generic.simple.direct_to_template', {'template': 'donate_thanks.html', 'extra_context': {'title': ugettext_lazy('Thanks for donation')}}),
    (r'^contact/$', 'django.views.generic.simple.direct_to_template', {'template': 'contact.html', 'extra_context': {'title': ugettext_lazy('Contact')}}),

    (r'^software/$', 'software.views.index'),

    (r'^software/(?P<software>[a-z_-]*)/$', 'software.views.page'),
    (r'^software/(?P<software>[a-z_-]*)/screenshots/$', 'software.views.screenshots'),

    (r'^publications/$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/index.html', 'extra_context': {'title': ugettext_lazy('Publications')}}),
    (r'^publications/debian/$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/debian/index.html', 'extra_context': {'title': u'Balíčky pro Debian'}}),
    (r'^publications/debian/01-uvod.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/debian/01-uvod.html', 'extra_context': {'title': u'Balíčky pro Debian - 1. Úvod'}}),
    (r'^publications/debian/02-control.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/debian/02-control.html', 'extra_context': {'title': u'Balíčky pro Debian - 2. Popisy balíčků'}}),
    (r'^publications/debian/03-copyright-changelog.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/debian/03-copyright-changelog.html', 'extra_context': {'title': u'Balíčky pro Debian - 3. Další informace v balíčku'}}),
    (r'^publications/debian/04-rules.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/debian/04-rules.html', 'extra_context': {'title': u'Balíčky pro Debian - 4. Kompilace balíčku a náš první balíček'}}),
    (r'^publications/debian/05-debhelper.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/debian/05-debhelper.html', 'extra_context': {'title': u'Balíčky pro Debian - 5. Debhelper a ti druzí'}}),
    (r'^publications/debian/06-install.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/debian/06-install.html', 'extra_context': {'title': u'Balíčky pro Debian - 6. Instalace souborů'}}),
    (r'^publications/debian/07-postinst.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/debian/07-postinst.html', 'extra_context': {'title': u'Balíčky pro Debian - 7. Skriptíky a debconf'}}),
    (r'^publications/debian/08-patche.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/debian/08-patche.html', 'extra_context': {'title': u'Balíčky pro Debian - 8. Záplaty a uchovávání zdrojového balíčku'}}),
    (r'^publications/debian/09-nastroje.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/debian/09-nastroje.html', 'extra_context': {'title': u'Balíčky pro Debian - 9. Užitečné nástroje'}}),
    (r'^publications/debian/10-specialni.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/debian/10-specialni.html', 'extra_context': {'title': u'Balíčky pro Debian - 10. Speciální balíčky'}}),
    (r'^publications/debian/11-distribuce.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/debian/11-distribuce.html', 'extra_context': {'title': u'Balíčky pro Debian - 11. Distribuce jako taková'}}),
    (r'^publications/debian/12-zaver.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/debian/12-zaver.html', 'extra_context': {'title': u'Balíčky pro Debian - 12. Závěr, aneb co se jinam nevešlo'}}),

    (r'^publications/linuxsoft/$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/linuxsoft/index.html', 'extra_context': {'title': u'Články na Linuxsoft.cz'}}),
    (r'^publications/linuxsoft/phpmyadmin-1-instalace.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/linuxsoft/phpmyadmin-1-instalace.html', 'extra_context': {'title': u'phpMyAdmin (1.) - instalace'}}),
    (r'^publications/linuxsoft/phpmyadmin-2-zakladni-pouzivani.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/linuxsoft/phpmyadmin-2-zakladni-pouzivani.html', 'extra_context': {'title': u'phpMyAdmin (2.) - základní používání'}}),
    (r'^publications/linuxsoft/phpmyadmin-3-konfigurace-rozsirenych-funkci.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/linuxsoft/phpmyadmin-3-konfigurace-rozsirenych-funkci.html', 'extra_context': {'title': u'phpMyAdmin (3.) - konfigurace rozšířených funkcí'}}),
    (r'^publications/linuxsoft/phpmyadmin-4-relace.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/linuxsoft/phpmyadmin-4-relace.html', 'extra_context': {'title': u'phpMyAdmin (4.) - relace'}}),
    (r'^publications/linuxsoft/phpmyadmin-5-vystup-relaci.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/linuxsoft/phpmyadmin-5-vystup-relaci.html', 'extra_context': {'title': u'phpMyAdmin (5.) - výstup relací'}}),
    (r'^publications/linuxsoft/phpmyadmin-6-mime-transformace.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/linuxsoft/phpmyadmin-6-mime-transformace.html', 'extra_context': {'title': u'phpMyAdmin (6.) - MIME transformace'}}),
    (r'^publications/linuxsoft/phpmyadmin-7-upravy-vzhledu.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/linuxsoft/phpmyadmin-7-upravy-vzhledu.html', 'extra_context': {'title': u'phpMyAdmin (7.) - Úpravy vzhledu'}}),
    (r'^publications/linuxsoft/phpmyadmin-8-tipy-a-triky.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/linuxsoft/phpmyadmin-8-tipy-a-triky.html', 'extra_context': {'title': u'phpMyAdmin (8.) - Tipy a triky'}}),
    (r'^publications/linuxsoft/lighttpd-lehky-webserver.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/linuxsoft/lighttpd-lehky-webserver.html', 'extra_context': {'title': u'Lighttpd - lehký webserver'}}),
    (r'^publications/linuxsoft/munin-monitorovani-serveru.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/linuxsoft/munin-monitorovani-serveru.html', 'extra_context': {'title': u'Munin - monitorování serverů'}}),
    (r'^publications/linuxsoft/prechod-na-softwarovy-raid-1-snadno-a-rychle.html$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/linuxsoft/prechod-na-softwarovy-raid-1-snadno-a-rychle.html', 'extra_context': {'title': u'Přechod na softwarový RAID 1 snadno a rychle'}}),

    (r'^publications/misc/$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/misc/index.html', 'extra_context': {'title': ugettext_lazy('Various articles')}}),
    (r'^publications/misc/debian-repository-howto/$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/misc/debian-repository-howto.html', 'extra_context': {'title': ugettext_lazy('Debian repository howto')}}),
    (r'^publications/misc/mobilni-telefony/$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/misc/mobilni-telefony.html', 'extra_context': {'title': u'Mobilní telefony v Linuxu'}}),
    (r'^publications/misc/alcatel-501-tricks/$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/misc/alcatel-501-tricks.html', 'extra_context': {'title': ugettext_lazy('Tricks for Alcatel 501')}}),
    (r'^publications/misc/alcatel-501-service-menu/$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/misc/alcatel-501-service-menu.html', 'extra_context': {'title': ugettext_lazy('Service menu in Alcatel 501')}}),
    (r'^publications/misc/phpmyadmin-state-future/$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/misc/phpmyadmin-state-future.html', 'extra_context': {'title': ugettext_lazy('State and future of phpMyAdmin')}}),
    (r'^publications/reviews/expert-python-programming/$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/reviews/expert-python-programming.html', 'extra_context': {'title': ugettext_lazy('Expert Python Programming review')}}),


    (r'^talks/$', 'django.views.generic.simple.direct_to_template', {'template': 'talks/index.html', 'extra_context': {'title': ugettext_lazy('Talks')}}),
    (r'^talks/2006/$', 'django.views.generic.simple.direct_to_template', {'template': 'talks/index-2006.html', 'extra_context': {'title': ugettext_lazy('Talks 2006')}}),
    (r'^talks/2006/linuxalt/$', 'django.views.generic.simple.direct_to_template', {'template': 'talks/linuxalt-2006.html', 'extra_context': {'title': ugettext_lazy('Mobile phones in Linux - LinuxAlt 2006')}}),
    (r'^talks/2012/$', 'django.views.generic.simple.direct_to_template', {'template': 'talks/index-2012.html', 'extra_context': {'title': ugettext_lazy('Talks 2012')}}),
    (r'^talks/2012/osc-weblate/$', 'django.views.generic.simple.direct_to_template', {'template': 'talks/osc-weblate-2012.html', 'extra_context': {'title': ugettext_lazy('Online translating using Weblate - openSUSE Conference 2012')}}),

    (r'^talks/2013/$', 'django.views.generic.simple.direct_to_template', {'template': 'talks/index-2013.html', 'extra_context': {'title': ugettext_lazy('Talks 2013')}}),
    (r'^talks/2013/python/$', 'django.views.generic.simple.direct_to_template', {'template': 'talks/python-2013.html', 'extra_context': {'title': ugettext_lazy('Python training at SUSE')}}),

    (r'^TCDJTCJVDANCF.html$', 'django.views.generic.simple.direct_to_template', {'template': 'TCDJTCJVDANCF.html', 'extra_context': {'title': 'TCDJTCJVDANCF'}}),

    (r'^admin/doc/', include('django.contrib.admindocs.urls')),
    (r'^admin/', include(admin.site.urls)),
    (r'^media/(?P<path>.*)$', 'django.views.static.serve',
        {'document_root': './media'}),

    (r'^software/ukolovnik/demo/$', 'django.views.generic.simple.redirect_to', {'url': 'http://ukolovnik.cihar.com/'}),
    (r'^thing/.*$', 'django.views.generic.simple.redirect_to', {'url': '/donate/'}),
)
