# -*- coding: UTF-8 -*-
from django.db import models, router, transaction
from taggit.managers import TaggableManager
from django.contrib.auth.models import User
from django.contrib.staticfiles.storage import staticfiles_storage
from django.conf import settings
from pathlib import Path
from urllib.parse import quote, urlencode, urljoin

from django.utils import timezone
from django.utils.text import Truncator
from django.utils.translation import gettext_lazy as _
from markdown_it import MarkdownIt
from turbohtml import PlainText, parse

LANGUAGES = (
    ("en_GB", "English"),
    ("cs_CZ", "Czech"),
)

SUMMARY_TEXT_OPTIONS = PlainText(width=0, links="none", images=False, layout="strict")
MARKDOWN_RENDERER = MarkdownIt("commonmark", {"html": True, "linkify": False})
BODY_SOURCE_FIELDS = frozenset({"body", "body_markup_type"})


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
    class MarkupType(models.TextChoices):
        HTML = "html", _("HTML")
        MARKDOWN = "markdown", _("Markdown")

    objects = BlogEntryQuerySet.as_manager()

    title = models.CharField(max_length=100)
    slug = models.SlugField(db_index=True, unique_for_date="date")
    alternate_slug = models.SlugField(db_index=True, default="", blank=True)
    date = models.DateTimeField(db_index=True)
    tags = TaggableManager()
    body = models.TextField()
    body_markup_type = models.CharField(
        choices=MarkupType.choices, default=MarkupType.MARKDOWN, max_length=30
    )
    body_rendered = models.TextField(db_column="_body_rendered", editable=False)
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
        filename = Path(self.image).name
        bundled = f"blog/og/{filename}"
        if bundled in staticfiles_storage.hashed_files:
            path = staticfiles_storage.url(bundled)
        else:
            path = f"{settings.MEDIA_URL}og/{quote(filename)}"
        return urljoin(f"{settings.BLOG_ORIGIN}/", path)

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

    def __str__(self) -> str:
        return self.title

    def all_tags(self):
        """
        Returns sorted list of tags.
        """
        return self.tags.order_by("slug")

    def auto_language_tags(self):
        verbose_lang = self.get_language_display()
        if not self.tags.filter(name=verbose_lang).exists():
            self.tags.add(verbose_lang)

    def get_auto_summary(self) -> str:
        document = parse(self.body_rendered)
        for element in document.select("pre"):
            element.decompose()
        for item in document.select("li"):
            # Keep list item boundaries without rendering bullets or numbers.
            item.tag = "div"

        text = document.to_text(SUMMARY_TEXT_OPTIONS)
        return next(
            (" ".join(line.split()) for line in text.splitlines() if line.strip()), ""
        )

    def auto_summary(self):
        if (self.summary == "" or self.summary is None) and self.body_rendered:
            summary = self.get_auto_summary()
            if summary:
                self.summary = summary
                super().save(using=self._state.db, update_fields=["summary"])

    def _sync_rendered_body(self, using, update_fields, force_insert) -> bool:
        previous = None
        if self.pk is not None and not force_insert:
            previous = (
                type(self)
                .objects.using(using)
                .select_for_update()
                .filter(pk=self.pk)
                .values_list("body", "body_markup_type", "body_rendered")
                .first()
            )

        if previous is None:
            body, markup_type = self.body, self.body_markup_type
        else:
            old_body, old_markup_type, old_rendered = previous
            body = (
                self.body
                if update_fields is None or "body" in update_fields
                else old_body
            )
            markup_type = (
                self.body_markup_type
                if update_fields is None or "body_markup_type" in update_fields
                else old_markup_type
            )
            if (body, markup_type) == (old_body, old_markup_type):
                self.body_rendered = old_rendered
                return False

        if markup_type == self.MarkupType.MARKDOWN:
            self.body_rendered = MARKDOWN_RENDERER.render(body)
        elif markup_type == self.MarkupType.HTML:
            self.body_rendered = body
        else:
            raise ValueError(f"Unsupported post markup type: {markup_type!r}")
        return True

    def save(
        self, *, force_insert=False, force_update=False, using=None, update_fields=None
    ):
        using = using or router.db_for_write(type(self), instance=self)
        if update_fields is not None:
            update_fields = frozenset(update_fields)
            if not update_fields:
                return
        elif not force_insert and using == self._state.db:
            # Match Django's partial save of deferred instances before loading
            # any additional fields to render the body.
            deferred = self.get_deferred_fields()
            if deferred:
                loaded = {
                    field.attname
                    for field in self._meta.concrete_fields
                    if not field.primary_key and field.attname not in deferred
                }
                if loaded:
                    update_fields = loaded

        with transaction.atomic(using=using):
            if update_fields is None or BODY_SOURCE_FIELDS & update_fields:
                rendered = self._sync_rendered_body(using, update_fields, force_insert)
                if rendered and update_fields is not None:
                    update_fields = update_fields | {"body_rendered"}

            super().save(
                force_insert=force_insert,
                force_update=force_update,
                using=using,
                update_fields=update_fields,
            )
            self.auto_language_tags()
            self.auto_summary()

    def generate_share_url(self, template):
        url = self._share_permalink()
        title = "Michal Čihař: %s" % self.title
        return template % {
            "url": url,
            "title": title,
            "summary": self.summary,
            "language": self.language,
            "tags": ",".join([t.name for t in self.all_tags()]),
        }

    def _share_permalink(self) -> str:
        return settings.BLOG_ORIGIN + self.get_absolute_url()

    def _share_text(self) -> str:
        return f"{self.title}\n{self._share_permalink()}"

    def get_twitter_url(self) -> str:
        query = urlencode(
            {
                "url": self._share_permalink(),
                "text": f"Michal Čihař: {self.title}",
                "via": "mcihar",
            }
        )
        return f"https://twitter.com/intent/tweet?{query}"

    def get_facebook_url(self) -> str:
        query = urlencode({"u": self._share_permalink()})
        return f"https://www.facebook.com/sharer.php?{query}"

    def get_bluesky_url(self) -> str:
        query = urlencode({"text": self._share_text()}, quote_via=quote)
        return f"https://bsky.app/intent/compose?{query}"

    def get_mastodon_url(self) -> str:
        text = quote(self._share_text(), safe="")
        return f"https://share.joinmastodon.org/#text={text}"

    def get_linkedin_url(self) -> str:
        query = urlencode({"url": self._share_permalink()})
        return f"https://www.linkedin.com/sharing/share-offsite/?{query}"

    def get_delicious_url(self):
        return self.generate_share_url(
            "http://www.delicious.com/save?url=%(url)s&title=%(title)s"
        )

    def get_digg_url(self):
        return self.generate_share_url(
            "http://digg.com/submit?phase=2&url=%(url)s&title=%(title)s"
        )

    def get_google_url(self):
        return self.generate_share_url(
            "http://www.google.com/bookmarks/mark?op=add&bkmk=%(url)s&title=%(title)s"
        )


class BlogComment(models.Model):
    post = models.ForeignKey(
        BlogEntry, on_delete=models.CASCADE, related_name="comments"
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    author_name = models.CharField(max_length=50, blank=True)
    author_email = models.EmailField(blank=True)
    author_url = models.URLField(blank=True)
    body = models.TextField()
    submitted_at = models.DateTimeField()

    class Meta:
        ordering = ("submitted_at", "pk")

    def __str__(self) -> str:
        return Truncator(" ".join(self.body.split())).chars(80)

    @property
    def display_name(self) -> str:
        if self.author is None:
            return self.author_name
        return (
            self.author.get_full_name()
            or self.author_name
            or self.author.get_username()
        )

    @property
    def display_email(self) -> str:
        if self.author is not None and self.author.email:
            return self.author.email
        return self.author_email
