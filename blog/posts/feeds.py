# -*- coding: UTF-8 -*-
from django.contrib.syndication.views import Feed
from tagging.models import Tag
from models import BlogEntry
from django.utils.feedgenerator import Atom1Feed, Rss201rev2Feed, RssUserland091Feed

class LatestEntriesFeedRSS2(Feed):
    feed_type = Rss201rev2Feed
    title = "Michal Čihař's Weblog"
    link = "/"
    description = "Random thoughts about everything..."

    def categories(self):
        return [t.name for t in Tag.objects.usage_for_model(BlogEntry)]

    def items(self):
        return BlogEntry.objects.order_by('-date')[:10]

    def item_title(self, item):
        return item.title

    def item_description(self, item):
        return item.body.rendered

    def item_author_name(self, obj):
        return obj.author.get_full_name()

    def item_author_email(self, obj):
        return obj.author.email

    def item_categories(self, obj):
        return [t.name for t in Tag.objects.get_for_object(obj)]

    def item_pubdate(self, obj):
        return obj.date

class LatestEntriesFeedRSS1(LatestEntriesFeedRSS2):
    feed_type = RssUserland091Feed

class LatestEntriesFeedAtom(LatestEntriesFeedRSS2):
    feed_type = Atom1Feed
    subtitle = LatestEntriesFeedRSS2.description
