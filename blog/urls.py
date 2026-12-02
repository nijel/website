from django.urls import include, re_path, path

from posts.models import BlogEntry
from posts.views import (
    BlogEntryView,
    BlogDayArchiveView,
    BlogMonthArchiveView,
    BlogYearArchiveView,
    BlogListView,
    BlogIndexView,
    LicenseView,
    SearchView,
    TagListView,
    pmaredir,
)
from posts.feeds import (
    LatestEntriesFeedRSS2,
    LatestEntriesFeedRSS1,
    LatestEntriesFeedAtom,
)
from posts.feeds import CategoryFeedRSS2, CategoryFeedRSS1, CategoryFeedAtom

from django.contrib.sitemaps import Sitemap
import django.contrib.sitemaps.views
from django.views.generic import RedirectView
from common import urls as common_urls

from django.conf import settings
import datetime


from django.contrib import admin

handler403 = common_urls.permission_denied
handler404 = common_urls.page_not_found
handler500 = common_urls.server_error


class PostSitemap(Sitemap):
    changefreq = "monthly"
    priority = 1.0

    def items(self):
        return BlogEntry.objects.published().order_by("-date")

    def lastmod(self, post):
        return post.date


class PagesSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.2
    pages = {
        "/license/": settings.BASE_DIR / "common/templates/common/license.html",
        "/search/": settings.BASE_DIR / "blog/templates/blog/search.html",
    }

    def items(self):
        return list(self.pages)

    def location(self, item):
        return item

    def lastmod(self, item):
        return datetime.datetime.fromtimestamp(
            self.pages[item].stat().st_mtime, tz=datetime.UTC
        )


class IndexSitemap(PagesSitemap):
    changefreq = "daily"
    priority = 0.9
    pages = {"/": settings.BASE_DIR / "blog/templates/blog/index.html"}

    def lastmod(self, item):
        template_date = super().lastmod(item)
        post = BlogEntry.objects.published().order_by("-date").first()
        return max(template_date, post.date) if post else template_date


sitemaps = {"posts": PostSitemap, "pages": PagesSitemap, "index": IndexSitemap}


urlpatterns = [
    *common_urls.urlpatterns,
    re_path(
        r"^archives/(?P<year>\d{4})/(?P<month>\d+)/(?P<day>\d+)/(?P<slug>[^/]+)/$",
        BlogEntryView.as_view(),
    ),
    re_path(
        r"^archives/(?P<year>\d{4})/(?P<month>\d+)/(?P<day>\d+)/(?P<slug>[^/]+)/.*$",
        RedirectView.as_view(url="/archives/%(year)s/%(month)s/%(day)s/%(slug)s/"),
    ),
    re_path(
        r"^archives/(?P<year>\d{4})/(?P<month>\d+)/(?P<day>\d+)/$",
        BlogDayArchiveView.as_view(),
    ),
    re_path(
        r"^archives/(?P<year>\d{4})/(?P<month>\d+)/$",
        BlogMonthArchiveView.as_view(),
    ),
    re_path(
        r"^archives/(?P<year>\d{4})/$",
        BlogYearArchiveView.as_view(),
    ),
    path(
        "archives/",
        BlogListView.as_view(),
    ),
    path(
        "",
        BlogIndexView.as_view(),
    ),
    re_path(
        r"^archives/(english|linux_|_)(?P<tag>.+)/$",
        RedirectView.as_view(url="/archives/%(tag)s/"),
    ),
    path(
        "archives/debian_gammu_phpmyadmin/",
        RedirectView.as_view(url="/archives/phpmyadmin/"),
    ),
    path(
        "archives/wammu_gammu_coding/",
        RedirectView.as_view(url="/archives/gammu/"),
    ),
    path(
        "archives/photo_uploader/",
        RedirectView.as_view(url="/archives/photo-uploader/"),
    ),
    re_path(
        r"^archives/(?P<tag>.*)_releases/$",
        RedirectView.as_view(url="/archives/%(tag)s/"),
    ),
    re_path(
        r"^archives/(?P<tag>.*)_releases/index-rss.xml$",
        RedirectView.as_view(url="/archives/%(tag)s/index-rss.xml"),
    ),
    re_path(
        r"^archives/(?P<slug>[a-zA-Z0-9_.-]+)/$",
        TagListView.as_view(),
    ),
    re_path(r"^atom.xml$", LatestEntriesFeedAtom()),
    re_path(r"^index.xml$", LatestEntriesFeedRSS1()),
    re_path(r"^rss.xml$", LatestEntriesFeedRSS2()),
    re_path(r"^comments.xml$", RedirectView.as_view(url="/atom.xml")),
    re_path(
        r"^archives/photo_uploader/index-rss.xml$",
        RedirectView.as_view(url="/archives/photo-uploader/index-rss.xml"),
    ),
    re_path(r"^archives/(?P<slug>[a-zA-Z0-9_.-]+)/index-rss.xml$", CategoryFeedRSS2()),
    re_path(r"^archives/(?P<slug>[a-zA-Z0-9_.-]+)/index.xml$", CategoryFeedRSS1()),
    re_path(r"^archives/(?P<slug>[a-zA-Z0-9_.-]+)/index-atom.xml$", CategoryFeedAtom()),
    re_path(
        r"^archives/(?P<tag>[^/]*)/[^/]*$",
        RedirectView.as_view(url="/archives/%(tag)s/"),
    ),
    re_path(
        r"^export/(?P<tag>[^/]*)/$",
        RedirectView.as_view(url="/archives/%(tag)s/"),
    ),
    path(
        "license/",
        LicenseView.as_view(),
    ),
    path(
        "search/",
        SearchView.as_view(),
    ),
    # Comments
    path("comments/", include("django_comments.urls")),
    # Sitemap
    re_path(
        r"^sitemap.xml$", django.contrib.sitemaps.views.index, {"sitemaps": sitemaps}
    ),
    path(
        "sitemap-<path:section>.xml",
        django.contrib.sitemaps.views.sitemap,
        {"sitemaps": sitemaps},
        name="django.contrib.sitemaps.views.sitemap",
    ),
    path("admin/", admin.site.urls),
    re_path(
        r"^media/(?P<path>.*)$", django.views.static.serve, {"document_root": "./media"}
    ),
    # Broken links
    re_path(r"^pmaredir/(?P<path>[^/]*)/$", pmaredir),
    path(
        "pmaredir/",
        RedirectView.as_view(
            url="/archives/phpmyadmin/?lang=cs_CZ&utm_source=phpmyadmin.cz"
        ),
    ),
    re_path(
        r"^(?P<link>\d{4}/.*)/index\.php$",
        RedirectView.as_view(url="/archives/%(link)s/"),
    ),
    re_path(
        r"^(?P<link>.*)/(_hide|_show|index\.php|comments/post/)$",
        RedirectView.as_view(url="/%(link)s"),
    ),
    re_path(
        r"^contact.php$",
        RedirectView.as_view(url="http://cihar.com/contact/"),
    ),
    re_path(
        r"^index.php$",
        RedirectView.as_view(url="/"),
    ),
    re_path(
        r"^sitemap.xml.gz$",
        RedirectView.as_view(url="/sitemap.xml"),
    ),
    re_path(
        r"^(?P<link>.*)/\)\.$",
        RedirectView.as_view(url="/%(link)s"),
    ),
    re_path(
        r"^(?P<link>.*)/&amp[^/]*$",
        RedirectView.as_view(url="/%(link)s"),
    ),
    re_path(
        r"^(?P<link>.*)/\)$",
        RedirectView.as_view(url="/%(link)s"),
    ),
    re_path(
        r"^(?P<link>.*)/\>$",
        RedirectView.as_view(url="/%(link)s"),
    ),
    re_path(
        r"^(?P<link>.*)/,$",
        RedirectView.as_view(url="/%(link)s"),
    ),
    re_path(
        r"^(?P<link>.*)/index\.php$",
        RedirectView.as_view(url="/%(link)s"),
    ),
    re_path(
        r"^mailto:.*$",
        RedirectView.as_view(url="http://cihar.com/contact/"),
    ),
    re_path(
        r"^thing/.*$",
        RedirectView.as_view(url="http://cihar.com/donate/"),
    ),
]
