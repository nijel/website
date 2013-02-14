from django.conf.urls.defaults import *

# Uncomment the next two lines to enable the admin:
from django.contrib import admin
admin.autodiscover()

from posts.models import BlogEntry
from posts.views import BlogEntryView
from posts.feeds import LatestEntriesFeedRSS2, LatestEntriesFeedRSS1, LatestEntriesFeedAtom
from posts.feeds import CategoryFeedRSS2, CategoryFeedRSS1, CategoryFeedAtom, CommentFeed

from tagging.models import Tag

from tagging.views import tagged_object_list

from django.contrib.sitemaps import GenericSitemap, Sitemap

from django.conf import settings
import os
import datetime

info_dict = {
	'queryset': BlogEntry.objects.filter(date__lt = datetime.datetime.now()),
	'date_field': 'date',
}

class IndexSitemap(Sitemap):
    changefreq = 'daily'
    priority = 0.9

    def items(self):
        return [
            ('/', '%s/index.html' % settings.HTML_ROOT),
            ]

    def location(self, item):
        return item[0]

    def lastmod(self, item):
        if item[1] is None:
            return None
        (mode, ino, dev, nlink, uid, gid, size, atime, mtime, ctime) = os.stat(item[1])
        last_post = BlogEntry.objects.order_by('-date')[0]
        return max(datetime.datetime.fromtimestamp(mtime), last_post.date)

class PagesSitemap(Sitemap):
    changefreq = 'monthly'
    priority = 0.2

    def items(self):
        return [
            ('/license/', '%s/license.html' % settings.HTML_ROOT),
            ('/search/', '%s/search.html' % settings.HTML_ROOT),
            ]

    def location(self, item):
        return item[0]

    def lastmod(self, item):
        if item[1] is None:
            return None
        (mode, ino, dev, nlink, uid, gid, size, atime, mtime, ctime) = os.stat(item[1])
        return datetime.datetime.fromtimestamp(mtime)

sitemaps = {
    'posts': GenericSitemap(
        info_dict,
        priority=1.0,
        changefreq='monthly'
    ),
    'pages': PagesSitemap(),
    'index': IndexSitemap(),
}

urlpatterns = patterns(

    '',

	url(
        r'^archives/(?P<year>\d{4})/(?P<month>\d+)/(?P<day>\d+)/(?P<slug>[^/]+)/$',
        BlogEntryView.as_view(),
    ),
	url(
        r'^archives/(?P<year>\d{4})/(?P<month>\d+)/(?P<day>\d+)/(?P<slug>[^/]+)/.*$',
        'django.views.generic.simple.redirect_to',
        {'url': '/archives/%(year)s/%(month)s/%(day)s/%(slug)s/'}
    ),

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
            'queryset': BlogEntry.objects.filter(date__lte = datetime.date.today()).order_by('-date'),
            'paginate_by': 10,
            'template_name': 'list/archive.html',
            'extra_context': {
                'title': 'Archives',
                'tags': Tag.objects.usage_for_model(BlogEntry),
            },
        }),

	(r'^$',
        'django.views.generic.date_based.archive_index',
        dict(info_dict, template_name='index.html', num_latest=10,extra_context = {'title': 'Weblog', 'tags': Tag.objects.usage_for_model(BlogEntry)})),

    (r'^archives/english(?P<tag>.+)/$', 'django.views.generic.simple.redirect_to', {'url': '/archives/%(tag)s/'}),
    (r'^archives/(?P<tag>.*)_releases/$', 'django.views.generic.simple.redirect_to', {'url': '/archives/%(tag)s/'}),
    (r'^archives/(?P<tag>.*)_releases/index-rss.xml$', 'django.views.generic.simple.redirect_to', {'url': '/archives/%(tag)s/index-rss.xml'}),
    (r'^archives/(?P<slug>[a-zA-Z0-9_.-]+)/$',
        'posts.views.tag_detail'),
    (r'^export/(?P<slug>[a-zA-Z0-9_.-]+)/$',
        'posts.views.tag_export'),

    (r'^atom.xml$', LatestEntriesFeedAtom()),
    (r'^index.xml$', LatestEntriesFeedRSS1()),
    (r'^rss.xml$', LatestEntriesFeedRSS2()),
    (r'^comments.xml$', CommentFeed()),

    (r'^archives/photo_uploader/index-rss.xml$', 'django.views.generic.simple.redirect_to', {'url': '/archives/photo-uploader/index-rss.xml'}),
    (r'^archives/(?P<slug>[a-zA-Z0-9_.-]+)/index-rss.xml$', CategoryFeedRSS2()),
    (r'^archives/(?P<slug>[a-zA-Z0-9_.-]+)/index.xml$', CategoryFeedRSS1()),
    (r'^archives/(?P<slug>[a-zA-Z0-9_.-]+)/index-atom.xml$', CategoryFeedAtom()),
    url(
        r'^archives/(?P<tag>[^/]*)/.*$',
        'django.views.generic.simple.redirect_to',
        {'url': '/archives/%(tag)s/'}
    ),

    (r'^license/$', 'django.views.generic.simple.direct_to_template', {'template': 'license.html', 'extra_context': {'title': 'License'}}),
    (r'^search/$', 'django.views.generic.simple.direct_to_template', {'template': 'search.html', 'extra_context': {'title': 'Search'}}),

    # Comments
    (r'^comments/', include('django.contrib.comments.urls')),

    # Sitemap
    (r'^sitemap.xml$', 'django.contrib.sitemaps.views.index', {'sitemaps': sitemaps}),
    (r'^sitemap-(?P<section>.+)\.xml$', 'django.contrib.sitemaps.views.sitemap', {'sitemaps': sitemaps}),

    # Uncomment the admin/doc line below and add 'django.contrib.admindocs'
    # to INSTALLED_APPS to enable admin documentation:
    (r'^admin/doc/', include('django.contrib.admindocs.urls')),

    # Uncomment the next line to enable the admin:
    (r'^admin/', include(admin.site.urls)),

    (r'^media/(?P<path>.*)$', 'django.views.static.serve',
        {'document_root': './media'}),

    # Broken links
    (r'^pmaredir/(?P<path>[^/]*)/$', 'posts.views.pmaredir'),
    (r'^pmaredir/$', 'django.views.generic.simple.redirect_to', {'url': '/archives/phpmyadmin/?lang=cs_CZ&utm_source=phpmyadmin.cz'}),
    (r'^(?P<link>\d{4}/.*)/index\.php$', 'django.views.generic.simple.redirect_to', {'url': '/archives/%(link)s'}),
    (r'^(?P<link>.*)/(_hide|_show|index\.php|comments/post/)$', 'django.views.generic.simple.redirect_to', {'url': '/%(link)s'}),
    (r'^contact.php$', 'django.views.generic.simple.redirect_to', {'url': 'http://cihar.com/contact/'}),
    (r'^index.php$', 'django.views.generic.simple.redirect_to', {'url': '/'}),
    (r'^sitemap.xml.gz$', 'django.views.generic.simple.redirect_to', {'url': '/sitemap.xml'}),
    (r'^(?P<link>.*)/\)\.$', 'django.views.generic.simple.redirect_to', {'url': '/%(link)s'}),
    (r'^(?P<link>.*)/&amp[^/]*$', 'django.views.generic.simple.redirect_to', {'url': '/%(link)s'}),
    (r'^(?P<link>.*)/\)$', 'django.views.generic.simple.redirect_to', {'url': '/%(link)s'}),
    (r'^(?P<link>.*)/\>$', 'django.views.generic.simple.redirect_to', {'url': '/%(link)s'}),
    (r'^(?P<link>.*)/,$', 'django.views.generic.simple.redirect_to', {'url': '/%(link)s'}),
    (r'^(?P<link>.*)/index\.php$', 'django.views.generic.simple.redirect_to', {'url': '/%(link)s'}),
    (r'^mailto:.*$', 'django.views.generic.simple.redirect_to', {'url': 'http://cihar.com/contact/'}),
    (r'^thing/.*$', 'django.views.generic.simple.redirect_to', {'url': 'http://cihar.com/donate/'}),
)
