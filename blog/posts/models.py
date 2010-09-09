from django.db import models
from tagging.fields import TagField
from markupfield.fields import MarkupField
from django.contrib.auth.models import User
import datetime

# Create your models here.
class BlogEntry(models.Model):
    title = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    date = models.DateTimeField(default=datetime.datetime.now)
    tags = TagField()
    body = MarkupField()
    author = models.ForeignKey(User)

    @models.permalink
    def get_absolute_url(self):
        return ('posts.views.entry', (), {
            'slug': self.slug,
            'year': self.date.year,
            'month': '%02d' % self.date.month,
            'day': '%02d' % self.date.day,
        })
