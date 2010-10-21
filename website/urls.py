from django.conf.urls.defaults import *

from django.contrib import admin
admin.autodiscover()

urlpatterns = patterns('',
    # Example:
    # (r'^website/', include('website.foo.urls')),

    (r'^license/$', 'django.views.generic.simple.direct_to_template', {'template': 'license.html', 'extra_context': {'title': 'License'}}),
    (r'^search/$', 'django.views.generic.simple.direct_to_template', {'template': 'search.html', 'extra_context': {'title': 'Search'}}),

    (r'^admin/doc/', include('django.contrib.admindocs.urls')),
    (r'^admin/', include(admin.site.urls)),
    (r'^media/(?P<path>.*)$', 'django.views.static.serve',
        {'document_root': './media'}),

)
