# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations
import datetime
import taggit.managers
import markupfield.fields
from django.conf import settings


class Migration(migrations.Migration):

    dependencies = [
        ('taggit', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='BlogEntry',
            fields=[
                ('id', models.AutoField(verbose_name='ID', serialize=False, auto_created=True, primary_key=True)),
                ('title', models.CharField(max_length=100)),
                ('slug', models.SlugField(unique_for_date='date')),
                ('alternate_slug', models.SlugField(default='', blank=True)),
                ('date', models.DateTimeField(default=datetime.datetime.now, db_index=True)),
                ('body', markupfield.fields.MarkupField()),
                ('body_markup_type', models.CharField(default='markdown', max_length=30, choices=[('', '--'), ('html', 'html'), ('plain', 'plain'), ('markdown', 'markdown'), ('restructuredtext', 'restructuredtext')])),
                ('summary', models.TextField(blank=True)),
                ('_body_rendered', models.TextField(editable=False)),
                ('language', models.CharField(default='en_GB', max_length=10, choices=[('en_GB', 'English'), ('cs_CZ', 'Czech')])),
                ('comments', models.IntegerField(default=0, choices=[(0, 'Auto'), (1, 'Force enabled'), (-1, 'Force disabled')])),
                ('author', models.ForeignKey(to=settings.AUTH_USER_MODEL, on_delete=models.deletion.CASCADE)),
                ('tags', taggit.managers.TaggableManager(to='taggit.Tag', through='taggit.TaggedItem', help_text='A comma-separated list of tags.', verbose_name='Tags')),
            ],
            options={
            },
            bases=(models.Model,),
        ),
    ]
