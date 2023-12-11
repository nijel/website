from django.urls import include, re_path, path

from posts.models import BlogEntry
from posts.views import (
    BlogEntryView, BlogDayArchiveView, BlogMonthArchiveView,
    BlogYearArchiveView, BlogListView, BlogIndexView,
    LicenseView, SearchView, TagListView, pmaredir,
)
from posts.feeds import LatestEntriesFeedRSS2, LatestEntriesFeedRSS1, LatestEntriesFeedAtom
from posts.feeds import CategoryFeedRSS2, CategoryFeedRSS1, CategoryFeedAtom

from taggit.models import Tag

from django.contrib.sitemaps import GenericSitemap, Sitemap
import django.contrib.sitemaps.views
from django.views.generic import RedirectView
import django.views.static

from django.conf import settings
import os
import datetime
from django.utils import timezone
from django.utils.timezone import make_aware


from django.contrib import admin
admin.autodiscover()

info_dict = {
	'queryset': BlogEntry.objects.filter(date__lt = timezone.now()),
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
        return max(make_aware(datetime.datetime.fromtimestamp(mtime)), last_post.date)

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
        return make_aware(datetime.datetime.fromtimestamp(mtime))

sitemaps = {
    'posts': GenericSitemap(
        info_dict,
        priority=1.0,
        changefreq='monthly'
    ),
    'pages': PagesSitemap(),
    'index': IndexSitemap(),
}

urlpatterns = [
    re_path(
        r'^archives/(?P<year>\d{4})/(?P<month>\d+)/(?P<day>\d+)/(?P<slug>[^/]+)/$',
        BlogEntryView.as_view(),
    ),
    re_path(
        r'^archives/(?P<year>\d{4})/(?P<month>\d+)/(?P<day>\d+)/(?P<slug>[^/]+)/.*$',
        RedirectView.as_view(url='/archives/%(year)s/%(month)s/%(day)s/%(slug)s/')
    ),
    re_path(
        r'^archives/(?P<year>\d{4})/(?P<month>\d+)/(?P<day>\d+)/$',
        BlogDayArchiveView.as_view(),
    ),
    re_path(
        r'^archives/(?P<year>\d{4})/(?P<month>\d+)/$',
        BlogMonthArchiveView.as_view(),
    ),
    re_path(
        r'^archives/(?P<year>\d{4})/$',
        BlogYearArchiveView.as_view(),
    ),

    path(
        'archives/',
        BlogListView.as_view(),
    ),

    path(
        '',
        BlogIndexView.as_view(),
    ),
    re_path(
        r'^archives/(english|linux_|_)(?P<tag>.+)/$',
        RedirectView.as_view(url='/archives/%(tag)s/'),
    ),
    path(
        'archives/debian_gammu_phpmyadmin/',
        RedirectView.as_view(url='/archives/phpmyadmin/'),
    ),
    path(
        'archives/wammu_gammu_coding/',
        RedirectView.as_view(url='/archives/gammu/'),
    ),
    path(
        'archives/photo_uploader/',
        RedirectView.as_view(url='/archives/photo-uploader/'),
    ),
    re_path(
        r'^archives/(?P<tag>.*)_releases/$',
        RedirectView.as_view(url='/archives/%(tag)s/'),
    ),
    re_path(
        r'^archives/(?P<tag>.*)_releases/index-rss.xml$',
        RedirectView.as_view(url='/archives/%(tag)s/index-rss.xml'),
    ),
    re_path(
        r'^archives/(?P<slug>[a-zA-Z0-9_.-]+)/$',
        TagListView.as_view(),
    ),
    re_path(r'^atom.xml$', LatestEntriesFeedAtom()),
    re_path(r'^index.xml$', LatestEntriesFeedRSS1()),
    re_path(r'^rss.xml$', LatestEntriesFeedRSS2()),
    re_path(r'^comments.xml$', RedirectView.as_view(url='/atom.xml')),

    re_path(
        r'^archives/photo_uploader/index-rss.xml$',
        RedirectView.as_view(url='/archives/photo-uploader/index-rss.xml'),
    ),
    re_path(r'^archives/(?P<slug>[a-zA-Z0-9_.-]+)/index-rss.xml$', CategoryFeedRSS2()),
    re_path(r'^archives/(?P<slug>[a-zA-Z0-9_.-]+)/index.xml$', CategoryFeedRSS1()),
    re_path(r'^archives/(?P<slug>[a-zA-Z0-9_.-]+)/index-atom.xml$', CategoryFeedAtom()),
    re_path(
        r'^archives/(?P<tag>[^/]*)/[^/]*$',
        RedirectView.as_view(url='/archives/%(tag)s/'),
    ),
    re_path(
        r'^export/(?P<tag>[^/]*)/$',
        RedirectView.as_view(url='/archives/%(tag)s/'),
    ),

    path(
        'license/',
        LicenseView.as_view(),
    ),
    path(
        'search/',
        SearchView.as_view(),
    ),

    # Comments
    path('comments/', include('django_comments.urls')),

    # Sitemap
    re_path(r'^sitemap.xml$', django.contrib.sitemaps.views.index, {'sitemaps': sitemaps}),
    re_path(r'^sitemap-(?P<section>.+)\.xml$', django.contrib.sitemaps.views.sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),

    path("admin/", admin.site.urls),

    re_path(
        r'^media/(?P<path>.*)$', django.views.static.serve,
        {'document_root': './media'}
    ),

    # Broken links
    re_path(r'^pmaredir/(?P<path>[^/]*)/$', pmaredir),
    path(
        'pmaredir/',
        RedirectView.as_view(url='/archives/phpmyadmin/?lang=cs_CZ&utm_source=phpmyadmin.cz'),
    ),
    re_path(
        r'^(?P<link>\d{4}/.*)/index\.php$',
        RedirectView.as_view(url='/archives/%(link)s/'),
    ),
    re_path(
        r'^(?P<link>.*)/(_hide|_show|index\.php|comments/post/)$',
        RedirectView.as_view(url='/%(link)s'),
    ),
    re_path(
        r'^contact.php$',
        RedirectView.as_view(url='http://cihar.com/contact/'),
    ),
    re_path(
        r'^index.php$',
        RedirectView.as_view(url='/'),
    ),
    re_path(
        r'^sitemap.xml.gz$',
        RedirectView.as_view(url='/sitemap.xml'),
    ),
    re_path(
        r'^(?P<link>.*)/\)\.$',
        RedirectView.as_view(url='/%(link)s'),
    ),
    re_path(
        r'^(?P<link>.*)/&amp[^/]*$',
        RedirectView.as_view(url='/%(link)s'),
    ),
    re_path(
        r'^(?P<link>.*)/\)$',
        RedirectView.as_view(url='/%(link)s'),
    ),
    re_path(
        r'^(?P<link>.*)/\>$',
        RedirectView.as_view(url='/%(link)s'),
    ),
    re_path(
        r'^(?P<link>.*)/,$',
        RedirectView.as_view(url='/%(link)s'),
    ),
    re_path(
        r'^(?P<link>.*)/index\.php$',
        RedirectView.as_view(url='/%(link)s'),
    ),
    re_path(
        r'^mailto:.*$',
        RedirectView.as_view(url='http://cihar.com/contact/'),
    ),
    re_path(
        r'^thing/.*$',
        RedirectView.as_view(url='http://cihar.com/donate/'),
    ),
]
