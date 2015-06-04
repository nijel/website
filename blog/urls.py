from django.conf.urls import patterns, include, url

# Uncomment the next two lines to enable the admin:
from django.contrib import admin
admin.autodiscover()

from posts.models import BlogEntry
from posts.views import (
    BlogEntryView, BlogDayArchiveView, BlogMonthArchiveView,
    BlogYearArchiveView, BlogListView, BlogIndexView,
    LicenseView, SearchView, TagListView,
)
from posts.feeds import LatestEntriesFeedRSS2, LatestEntriesFeedRSS1, LatestEntriesFeedAtom
from posts.feeds import CategoryFeedRSS2, CategoryFeedRSS1, CategoryFeedAtom, CommentFeed

from taggit.models import Tag

from django.contrib.sitemaps import GenericSitemap, Sitemap
from django.views.generic import RedirectView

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
        RedirectView.as_view(url='/archives/%(year)s/%(month)s/%(day)s/%(slug)s/')
    ),
	url(
        r'^archives/(?P<year>\d{4})/(?P<month>\d+)/(?P<day>\d+)/$',
        BlogDayArchiveView.as_view(),
    ),
	url(
        r'^archives/(?P<year>\d{4})/(?P<month>\d+)/$',
        BlogMonthArchiveView.as_view(),
    ),
	url(
        r'^archives/(?P<year>\d{4})/$',
        BlogYearArchiveView.as_view(),
    ),

	url(
        r'^archives/$',
        BlogListView.as_view(),
    ),

	url(
        r'^$',
        BlogIndexView.as_view(),
    ),
    (
        r'^archives/(english|linux_|_)(?P<tag>.+)/$',
        RedirectView.as_view(url='/archives/%(tag)s/'),
    ),
    (
        r'^archives/debian_gammu_phpmyadmin/$',
        RedirectView.as_view(url='/archives/phpmyadmin/'),
    ),
    (
        r'^archives/wammu_gammu_coding/$',
        RedirectView.as_view(url='/archives/gammu/'),
    ),
    (
        r'^archives/photo_uploader/$',
        RedirectView.as_view(url='/archives/photo-uploader/'),
    ),
    (
        r'^archives/(?P<tag>.*)_releases/$',
        RedirectView.as_view(url='/archives/%(tag)s/'),
    ),
    (
        r'^archives/(?P<tag>.*)_releases/index-rss.xml$',
        RedirectView.as_view(url='/archives/%(tag)s/index-rss.xml'),
    ),
    url(
        r'^archives/(?P<slug>[a-zA-Z0-9_.-]+)/$',
        TagListView.as_view(),
    ),
    (r'^atom.xml$', LatestEntriesFeedAtom()),
    (r'^index.xml$', LatestEntriesFeedRSS1()),
    (r'^rss.xml$', LatestEntriesFeedRSS2()),
    (r'^comments.xml$', CommentFeed()),

    (
        r'^archives/photo_uploader/index-rss.xml$',
        RedirectView.as_view(url='/archives/photo-uploader/index-rss.xml'),
    ),
    (r'^archives/(?P<slug>[a-zA-Z0-9_.-]+)/index-rss.xml$', CategoryFeedRSS2()),
    (r'^archives/(?P<slug>[a-zA-Z0-9_.-]+)/index.xml$', CategoryFeedRSS1()),
    (r'^archives/(?P<slug>[a-zA-Z0-9_.-]+)/index-atom.xml$', CategoryFeedAtom()),
    url(
        r'^archives/(?P<tag>[^/]*)/.*$',
        RedirectView.as_view(url='/archives/%(tag)s/'),
    ),
    url(
        r'^export/(?P<tag>[^/]*)/$',
        RedirectView.as_view(url='/archives/%(tag)s/'),
    ),

    url(
        r'^license/$',
        LicenseView.as_view(),
    ),
    url(
        r'^search/$',
        SearchView.as_view(),
    ),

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
        {'document_root': './media'}
    ),

    # Broken links
    (r'^pmaredir/(?P<path>[^/]*)/$', 'posts.views.pmaredir'),
    (
        r'^pmaredir/$',
        RedirectView.as_view(url='/archives/phpmyadmin/?lang=cs_CZ&utm_source=phpmyadmin.cz'),
    ),
    (
        r'^(?P<link>\d{4}/.*)/index\.php$',
        RedirectView.as_view(url='/archives/%(link)s/'),
    ),
    (
        r'^(?P<link>.*)/(_hide|_show|index\.php|comments/post/)$',
        RedirectView.as_view(url='/%(link)s'),
    ),
    (
        r'^contact.php$',
        RedirectView.as_view(url='http://cihar.com/contact/'),
    ),
    (
        r'^index.php$',
        RedirectView.as_view(url='/'),
    ),
    (
        r'^sitemap.xml.gz$',
        RedirectView.as_view(url='/sitemap.xml'),
    ),
    (
        r'^(?P<link>.*)/\)\.$',
        RedirectView.as_view(url='/%(link)s'),
    ),
    (
        r'^(?P<link>.*)/&amp[^/]*$',
        RedirectView.as_view(url='/%(link)s'),
    ),
    (
        r'^(?P<link>.*)/\)$',
        RedirectView.as_view(url='/%(link)s'),
    ),
    (
        r'^(?P<link>.*)/\>$',
        RedirectView.as_view(url='/%(link)s'),
    ),
    (
        r'^(?P<link>.*)/,$',
        RedirectView.as_view(url='/%(link)s'),
    ),
    (
        r'^(?P<link>.*)/index\.php$',
        RedirectView.as_view(url='/%(link)s'),
    ),
    (
        r'^mailto:.*$',
        RedirectView.as_view(url='http://cihar.com/contact/'),
    ),
    (
        r'^thing/.*$',
        RedirectView.as_view(url='http://cihar.com/donate/'),
    ),
)
