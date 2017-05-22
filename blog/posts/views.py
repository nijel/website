from django.core.paginator import Paginator
from django.template import RequestContext, loader
from django.shortcuts import render_to_response, get_object_or_404
from django.views.generic.base import TemplateView
from django.views.generic.detail import BaseDetailView
from django.views.generic.dates import (
    DayArchiveView, MonthArchiveView, YearArchiveView,
    ArchiveIndexView, DateDetailView, _date_from_string,
)
from django.views.generic.list import ListView
from django.http import HttpResponsePermanentRedirect, HttpResponseForbidden
from django.http import Http404

from taggit.models import Tag

from models import BlogEntry

import datetime

def index(request):

    paginator = Paginator(BlogEntry.objects.filter(date__lte = datetime.datetime.today()).order_by('-date'), 10, orphans = 1)

    try:
        page = int(request.GET.get('page', '1'))
        if page < 1:
            page = 0
        elif page > paginator.num_pages:
            page = paginator.num_pages
    except ValueError:
        page = 1

    return render_to_response('index.html', RequestContext(request, {
        'paginator': paginator.page(page),
        'title': 'Weblog',
    }))

def pmaredir(request, path):
    params = '?utm_source=phpmyadmin.cz&utm_term=%s' % path
    try:
        blog = BlogEntry.objects.get(slug = path)
        return HttpResponsePermanentRedirect(blog.get_absolute_url() + params)
    except:
        return HttpResponsePermanentRedirect('/archives/phpmyadmin/' + params)

class TagListView(ListView):
    paginate_by = 10
    template_name = 'list/tags.html'

    def get_queryset(self):
        self.tag = get_object_or_404(Tag, slug=self.kwargs['slug'])
        result = BlogEntry.objects.filter(
            tags=self.tag,
            date__lte = datetime.datetime.today()
        )
        if 'lang' in self.request.GET:
            result = result.filter(language=self.request.GET['lang'])
        return result.order_by('-date')

    def get_context_data(self, *args, **kwargs):
        context = super(TagListView, self).get_context_data(*args, **kwargs)
        context['title'] = 'Blog Archives for {0}'.format(self.tag)
        context['tag'] = self.tag
        context['tags'] = Tag.objects.order_by('slug')
        return context


def csrf_failure(request, reason=''):
    template = loader.get_template('csrf.html')
    return HttpResponseForbidden(template.render(RequestContext(request, {
        'reason': reason,
    })))


class BlogEntryView(DateDetailView):
    template_name = 'entry_detail.html'
    month_format = '%m'
    queryset = BlogEntry.objects.all()
    date_field = 'date'

    def get_allow_future(self):
        return self.request.user.is_superuser

    def fixup_alternate(self, slug):
        self.slug_field = 'alternate_slug'

    def fixup_underscore(self, slug):
        self.kwargs['slug'] = slug.replace('-', '_')
        self.slug_field = 'slug'

    def fixup_multi_underscore(self, slug):
        self.kwargs['slug'] = slug.replace('___', '_')
        self.slug_field = 'slug'

    def fixup_startswith(self, slug):
        self.slug_field = 'slug'
        year = self.get_year()
        month = self.get_month()
        day = self.get_day()
        date = _date_from_string(year, self.get_year_format(),
                                 month, self.get_month_format(),
                                 day, self.get_day_format())
        lookup_kwargs = self._make_single_date_lookup(date)
        queryset = self.get_queryset().filter(**lookup_kwargs)
        for item in queryset:
            if slug.startswith(item.slug):
                self.kwargs['slug'] = item.slug
                return
        raise Http404('Failed to match')

    def fix_broken_url(self):
        fixups = (
            self.fixup_alternate,
            self.fixup_underscore,
            self.fixup_multi_underscore,
            self.fixup_startswith,
        )
        slug = self.kwargs['slug']

        for fixup in fixups:
            try:
                fixup(slug)
                return super(BaseDetailView, self).get_object()
            except Http404:
                continue
            except BlogEntry.MultipleObjectsReturned:
                continue

        return None


    def get(self, request, *args, **kwargs):
        try:
            return super(BlogEntryView, self).get(request, *args, **kwargs)
        except Http404:
            fixed_entry = self.fix_broken_url()

            if fixed_entry is None:
                raise Http404('Could not find matching entry')

            return HttpResponsePermanentRedirect(fixed_entry.get_absolute_url())

class BlogDayArchiveView(DayArchiveView):
    model = BlogEntry
    date_field = "date"
    allow_future = False
    template_name = 'list/day.html'
    month_format = '%m'
    allow_empty = True

class BlogMonthArchiveView(MonthArchiveView):
    model = BlogEntry
    date_field = "date"
    allow_future = False
    template_name = 'list/month.html'
    month_format = '%m'
    allow_empty = True
    paginate_by = 10

class BlogYearArchiveView(YearArchiveView):
    model = BlogEntry
    date_field = "date"
    allow_future = False
    template_name = 'list/year.html'
    allow_empty = True
    make_object_list = True
    paginate_by = 10

class BlogListView(ListView):
    paginate_by = 10
    template_name = 'list/archive.html'

    def get_context_data(self, *args, **kwargs):
        context = super(BlogListView, self).get_context_data(*args, **kwargs)
        context['title'] = 'Blog Archives'
        context['tags'] = Tag.objects.order_by('slug')
        return context

    def get_queryset(self):
        return BlogEntry.objects.filter(date__lte = datetime.date.today()).order_by('-date')


class BlogIndexView(ArchiveIndexView):
    model = BlogEntry
    template_name = 'index.html'
    paginate_by = 10
    date_field = "date"
    allow_future = False

    def get_context_data(self, *args, **kwargs):
        context = super(BlogIndexView, self).get_context_data(*args, **kwargs)
        context['title'] = 'Weblog'
        context['tags'] = Tag.objects.order_by('slug')
        return context


class LicenseView(TemplateView):
    template_name = 'license.html'

    def get_context_data(self, *args, **kwargs):
        context = super(LicenseView, self).get_context_data(*args, **kwargs)
        context['title'] = 'License'
        return context


class SearchView(TemplateView):
    template_name = 'search.html'

    def get_context_data(self, *args, **kwargs):
        context = super(SearchView, self).get_context_data(*args, **kwargs)
        context['title'] = 'Search'
        return context
