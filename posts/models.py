# -*- coding: UTF-8 -*-
from django.db import models
from taggit.managers import TaggableManager
from markupfield.fields import MarkupField
from django.contrib.auth.models import User
from django.conf import settings
import html2text
from pathlib import Path
from urllib.parse import quote

from django.utils import timezone

LANGUAGES = (
    ("en_GB", "English"),
    ("cs_CZ", "Czech"),
)


def image_directory():
    path = settings.MEDIA_ROOT / "og"
    if not path.is_dir():
        path = settings.BASE_DIR / "blog/static/blog/og"
    return str(path)


class BlogEntryQuerySet(models.QuerySet):
    def published(self):
        return self.filter(date__lte=timezone.now())


# Create your models here.
class BlogEntry(models.Model):
    objects = BlogEntryQuerySet.as_manager()

    title = models.CharField(max_length=100)
    slug = models.SlugField(db_index=True, unique_for_date="date")
    alternate_slug = models.SlugField(db_index=True, default="", blank=True)
    date = models.DateTimeField(db_index=True)
    tags = TaggableManager()
    body = MarkupField(default_markup_type="markdown")
    summary = models.TextField(blank=True)
    language = models.CharField(choices=LANGUAGES, default="en_GB", max_length=10)
    author = models.ForeignKey(User, editable=False, on_delete=models.deletion.CASCADE)
    image = models.FilePathField(
        blank=True, path=image_directory, match=r".*\.png$", help_text="Opengraph image"
    )
    image_url = models.URLField(blank=True, help_text="Opengraph image URL")

    def get_image_path(self):
        if self.image_url:
            return self.image_url
        if not self.image:
            return None
        # Existing rows may hold absolute paths from the previous host.
        return f"{settings.BLOG_ORIGIN}/media/og/{quote(Path(self.image).name)}"

    def get_absolute_url(self):
        date = self.date
        if timezone.is_aware(date):
            date = timezone.localtime(date, timezone.get_default_timezone())
        return "/archives/%(year)d/%(month)02d/%(day)02d/%(slug)s/" % {
            "slug": self.slug,
            "year": date.year,
            "month": date.month,
            "day": date.day,
        }

    def __unicode__(self):
        return "<BlogEntry:%s>" % self.title

    def all_tags(self):
        """
        Returns sorted list of tags.
        """
        return self.tags.order_by("slug")

    def auto_language_tags(self):
        verbose_lang = self.get_language_display()
        if not self.tags.filter(name=verbose_lang).exists():
            self.tags.add(verbose_lang)

    def get_auto_summary(self):
        h2t = html2text.HTML2Text()
        h2t.body_width = 0
        h2t.ignore_images = True
        h2t.ignore_links = True
        h2t.ignore_emphasis = True
        text = h2t.handle(self.body.rendered)
        return next(iter(text.splitlines()), "")

    def auto_summary(self):
        if (self.summary == "" or self.summary is None) and self.body.rendered:
            self.summary = self.get_auto_summary()
            self.save()

    def save(self, *args, **kwargs):
        super(BlogEntry, self).save(*args, **kwargs)
        self.auto_language_tags()
        self.auto_summary()

    def generate_share_url(self, template):
        url = settings.BLOG_ORIGIN + self.get_absolute_url()
        title = "Michal Čihař: %s" % self.title
        return template % {
            "url": url,
            "title": title,
            "summary": self.summary,
            "language": self.language,
            "tags": ",".join([t.name for t in self.all_tags()]),
        }

    def get_twitter_url(self):
        return self.generate_share_url(
            "http://twitter.com/share?url=%(url)s&text=%(title)s&via=mcihar"
        )

    def get_delicious_url(self):
        return self.generate_share_url(
            "http://www.delicious.com/save?url=%(url)s&title=%(title)s"
        )

    def get_digg_url(self):
        return self.generate_share_url(
            "http://digg.com/submit?phase=2&url=%(url)s&title=%(title)s"
        )

    def get_facebook_url(self):
        return self.generate_share_url(
            "http://www.facebook.com/sharer.php?u=%(url)s&t=%(title)s"
        )

    def get_google_url(self):
        return self.generate_share_url(
            "http://www.google.com/bookmarks/mark?op=add&bkmk=%(url)s&title=%(title)s"
        )
