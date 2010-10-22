# -*- coding: UTF-8 -*-
from django.conf.urls.defaults import *

from django.contrib import admin
admin.autodiscover()

urlpatterns = patterns('',
    # Example:
    # (r'^website/', include('website.foo.urls')),

    (r'^$', 'django.views.generic.simple.direct_to_template', {'template': 'index.html', 'extra_context': {'title': 'cihar.com'}}),
    (r'^license/$', 'django.views.generic.simple.direct_to_template', {'template': 'license.html', 'extra_context': {'title': 'License'}}),
    (r'^search/$', 'django.views.generic.simple.direct_to_template', {'template': 'search.html', 'extra_context': {'title': 'Search'}}),
    (r'^donate/$', 'django.views.generic.simple.direct_to_template', {'template': 'donate_page.html', 'extra_context': {'title': 'Donate'}}),


    (r'^publications/$', 'django.views.generic.simple.direct_to_template', {'template': 'publications/index.html', 'extra_context': {'title': 'Publications'}}),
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

    (r'^admin/doc/', include('django.contrib.admindocs.urls')),
    (r'^admin/', include(admin.site.urls)),
    (r'^media/(?P<path>.*)$', 'django.views.static.serve',
        {'document_root': './media'}),

)
