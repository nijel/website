# -*- coding: UTF-8 -*-
from django.db import models
from taggit.managers import TaggableManager
from markupfield.fields import MarkupField
from django.contrib.auth.models import User
from django.conf import settings
from django_comments.signals import comment_will_be_posted
from django_comments.models import Comment
import akismet
import datetime
import html2text
import os.path

LANGUAGES = (
    ('en_GB', 'English'),
    ('cs_CZ', 'Czech'),
    )

IMAGES = os.path.join(settings.MEDIA_ROOT, 'og')

# Create your models here.
class BlogEntry(models.Model):
    title = models.CharField(max_length=100)
    slug = models.SlugField(db_index = True, unique_for_date='date')
    alternate_slug = models.SlugField(db_index=True, default='', blank=True)
    date = models.DateTimeField(default=datetime.datetime.now, db_index = True)
    tags = TaggableManager()
    body = MarkupField(default_markup_type='markdown')
    summary = models.TextField(blank = True)
    language = models.CharField(choices = LANGUAGES, default = 'en_GB', max_length = 10)
    author = models.ForeignKey(User, editable=False)
    comments = models.IntegerField(choices = ((0,'Auto'),(1,'Force enabled'),(-1,'Force disabled')), default = 0)
    image = models.FilePathField(
        blank=True,
        path=IMAGES,
        match='.*\.png$',
        help_text='Opengraph image'
    )
    image_url = models.URLField(
        blank=True,
        help_text='Opengraph image URL'
    )

    def get_image_path(self):
        if self.image_url:
            return self.image_url
        if not self.image:
            return None
        return '/'.join((
            'https://blog.cihar.com/media/og',
            self.image[len(IMAGES):].lstrip('/')
        ))

    def get_absolute_url(self):
        return '/archives/%(year)d/%(month)02d/%(day)02d/%(slug)s/' % {
            'slug': self.slug,
            'year': self.date.year,
            'month': self.date.month,
            'day': self.date.day,
        }

    def __unicode__(self):
        return '<BlogEntry:%s>' % self.title

    def all_tags(self):
        '''
        Returns sorted list of tags.
        '''
        return self.tags.order_by('slug')

    @property
    def comments_expired(self):
        if self.comments == 1:
            return False
        elif self.comments == -1:
            return True
        delta = datetime.datetime.now() - self.date
        return delta.days > 60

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
        return text.splitlines()[0]

    def auto_summary(self):
        if ((self.summary == '' or self.summary is None) and
                self.body.rendered):
            self.summary = self.get_auto_summary()
            self.save()

    def save(self, *args, **kwargs):
        super(BlogEntry, self).save(*args, **kwargs)
        self.auto_language_tags()
        self.auto_summary()


    def generate_share_url(self, template):
        url = 'https://blog.cihar.com%s' % self.get_absolute_url()
        title = u'Michal Čihař: %s' % self.title
        return template % {
            'url': url,
            'title': title,
            'summary': self.summary,
            'language': self.language,
            'tags': ','.join([t.name for t in self.all_tags()]),
        }

    def get_twitter_url(self):
        return self.generate_share_url('http://twitter.com/share?url=%(url)s&text=%(title)s&via=mcihar')

    def get_delicious_url(self):
        return self.generate_share_url('http://www.delicious.com/save?url=%(url)s&title=%(title)s')

    def get_digg_url(self):
        return self.generate_share_url('http://digg.com/submit?phase=2&url=%(url)s&title=%(title)s')

    def get_facebook_url(self):
        return self.generate_share_url('http://www.facebook.com/sharer.php?u=%(url)s&t=%(title)s')

    def get_google_url(self):
        return self.generate_share_url('http://www.google.com/bookmarks/mark?op=add&bkmk=%(url)s&title=%(title)s')


def spam_check(sender, comment, request, **kwargs):
    akismet.USERAGENT = 'blog.cihar.com/0.1'

    try:
        real_key = akismet.verify_key(
            settings.AKISMET_API_KEY,
            'http://blog.cihar.com',
        )
        if real_key:
            is_spam = akismet.comment_check(
                settings.AKISMET_API_KEY,
                'http://blog.cihar.com',
                request.META['REMOTE_ADDR'],
                request.META['HTTP_USER_AGENT'],
                comment_content=comment.comment.encode('utf-8')
            )
            if is_spam:
                return False
            else:
                return True
    except akismet.AkismetError, e:
        print 'Something went wrong, allowing comment'
        print e.response, e.statuscode
        return True

comment_will_be_posted.connect(
    spam_check,
    sender=Comment,
    dispatch_uid="comment_spam_check_akismet"
)
