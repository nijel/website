from django.conf.urls.defaults import *

# Uncomment the next two lines to enable the admin:
from django.contrib import admin
admin.autodiscover()

from posts.models import BlogEntry
from posts.feeds import LatestEntriesFeedRSS2, LatestEntriesFeedRSS1, LatestEntriesFeedAtom
from posts.feeds import CategoryFeedRSS2, CategoryFeedRSS1, CategoryFeedAtom

from tagging.models import Tag

from tagging.views import tagged_object_list


info_dict = {
	'queryset': BlogEntry.objects.all(),
	'date_field': 'date',
}


urlpatterns = patterns(

    '',

	(r'^archives/(?P<year>\d{4})/(?P<month>\d+)/(?P<day>\d+)/(?P<slug>[^/]+)/$',
        'django.views.generic.date_based.object_detail',
        dict(info_dict, template_name='entry_detail.html', month_format='%m')),

	(r'^archives/(?P<year>\d{4})/(?P<month>\d+)/(?P<day>\d+)/$',
        'django.views.generic.date_based.archive_day',
        dict(info_dict,template_name='list/day.html', month_format='%m', allow_empty=True)),

	(r'^archives/(?P<year>\d{4})/(?P<month>\d+)/$',
        'django.views.generic.date_based.archive_month',
        dict(info_dict, template_name='list/month.html', month_format='%m', allow_empty=True)),

	(r'^archives/(?P<year>\d{4})/$',
        'django.views.generic.date_based.archive_year',
        dict(info_dict, template_name='list/year.html', make_object_list=True)),

	(r'^archives/$',
        'django.views.generic.list_detail.object_list', {
            'queryset': BlogEntry.objects.order_by('-date'),
            'paginate_by': 15,
            'template_name': 'list/archive.html',
            'extra_context': {
                'title': 'Archives',
                'tags': Tag.objects.usage_for_model(BlogEntry),
            },
        }),

	(r'^$',
        'django.views.generic.date_based.archive_index',
        dict(info_dict, template_name='index.html', extra_context = {'title': 'Weblog', 'tags': Tag.objects.usage_for_model(BlogEntry)})),

    (r'^archives/(?P<slug>[a-zA-Z0-9_.-]+)/$',
        'posts.views.tag_detail'),

    (r'^atom.xml$', LatestEntriesFeedAtom()),
    (r'^index.xml$', LatestEntriesFeedRSS1()),
    (r'^rss.xml$', LatestEntriesFeedRSS2()),

    (r'^archives/(?P<slug>[a-zA-Z0-9_.-]+)/index-rss.xml$', CategoryFeedRSS2()),
    (r'^archives/(?P<slug>[a-zA-Z0-9_.-]+)/index.xml$', CategoryFeedRSS1()),
    (r'^archives/(?P<slug>[a-zA-Z0-9_.-]+)/index-atom.xml$', CategoryFeedAtom()),

    (r'^license/$', 'django.views.generic.simple.direct_to_template', {'template': 'license.html', 'extra_context': {'title': 'License'}}),
    (r'^search/$', 'django.views.generic.simple.direct_to_template', {'template': 'search.html', 'extra_context': {'title': 'Search'}}),

    # Uncomment the admin/doc line below and add 'django.contrib.admindocs'
    # to INSTALLED_APPS to enable admin documentation:
    (r'^admin/doc/', include('django.contrib.admindocs.urls')),

    # Uncomment the next line to enable the admin:
    (r'^admin/', include(admin.site.urls)),

    (r'^media/(?P<path>.*)$', 'django.views.static.serve',
        {'document_root': './media'}),
)
