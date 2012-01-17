# -*- coding: UTF-8 -*-
from django.template.defaultfilters import title
from django.contrib.syndication.views import Feed
from tagging.models import Tag, TaggedItem
from models import BlogEntry
from templatetags.tagslugify import tagslugify
from django.shortcuts import get_object_or_404
from django.utils.feedgenerator import Atom1Feed, Rss201rev2Feed, RssUserland091Feed
from django.contrib.comments.feeds import LatestCommentFeed
from django.template.loader import render_to_string

import datetime

class LatestEntriesFeedRSS2(Feed):
    feed_type = Rss201rev2Feed
    title = u"Michal Čihař's Weblog"
    link = "/"
    description = "Random thoughts about everything..."
    utm_source = 'rss2'

    def categories(self):
        return [t.name for t in Tag.objects.usage_for_model(BlogEntry)]

    def items(self):
        return BlogEntry.objects.filter(date__lte = datetime.datetime.now()).order_by('-date')[:10]

    def item_title(self, item):
        return item.title

    def item_description(self, item):
        return render_to_string('entry_rss.html', {'object': item})

    def item_author_name(self, obj):
        return obj.author.get_full_name()

    def item_author_email(self, obj):
        return obj.author.email

    def item_categories(self, obj):
        return [t.name for t in Tag.objects.get_for_object(obj)]

    def item_pubdate(self, obj):
        return obj.date

    def item_link(self, obj):
        return '%s?utm_source=%s' % (obj.get_absolute_url(), self.utm_source)

class LatestEntriesFeedRSS1(LatestEntriesFeedRSS2):
    feed_type = RssUserland091Feed
    utm_source = 'rss1'

class LatestEntriesFeedAtom(LatestEntriesFeedRSS2):
    feed_type = Atom1Feed
    utm_source = 'atom1'
    subtitle = LatestEntriesFeedRSS2.description

class CategoryFeedRSS2(LatestEntriesFeedRSS2):
    def get_object(self, request, slug):
        unslug = slug.replace('_', ' ')
        return get_object_or_404(Tag, name=unslug)

    def items(self, obj):
        return TaggedItem.objects.get_by_model(BlogEntry, obj).filter(date__lte = datetime.datetime.now()).order_by('-date')[:10]

    def title(self, obj):
        return u"Michal Čihař's Weblog, posts tagged by %s" % title(obj.name)

    def link(self, obj):
        return '/archives/%s/' % tagslugify(obj.name)

    def description(self, obj):
        return "Random thoughts about everything tagged by %s" % title(obj.name)

class CategoryFeedRSS1(CategoryFeedRSS2):
    feed_type = RssUserland091Feed

class CategoryFeedAtom(CategoryFeedRSS2):
    feed_type = Atom1Feed
    subtitle = CategoryFeedRSS2.description

class CommentFeed(LatestCommentFeed):
    utm_source = 'rss-comments'
    def item_link(self, obj):
        return 'http://blog.cihar.com%s?utm_source=%s#c%d' % (obj.content_object.get_absolute_url(), self.utm_source, obj.id)
