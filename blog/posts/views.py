from django.core.paginator import Paginator
from django.template import RequestContext, loader
from django.shortcuts import render_to_response, get_object_or_404
from django.views.generic.list_detail import object_list
from django.views.generic.dates import DateDetailView
from django.views.generic.detail import BaseDetailView
from django.http import HttpResponsePermanentRedirect, HttpResponseForbidden
from django.http import Http404

from tagging.models import Tag,TaggedItem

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

def tag_detail(request, slug):
    unslug = slug.replace('_', ' ')
    tag = get_object_or_404(Tag, name=unslug)
    qs = TaggedItem.objects.get_by_model(BlogEntry, tag).filter(date__lte = datetime.datetime.today()).order_by('-date')
    if 'lang' in request.GET:
        qs = qs.filter(language = request.GET['lang'])
    if 'page' in request.GET:
        append = ', page %s' % request.GET['page']
    else:
        append = ''
    return object_list(request, queryset=qs, extra_context={
            'tag': slug,
            'tags': Tag.objects.usage_for_model(BlogEntry),
            'title': 'Posts tagged by %s%s' % (unslug, append),
            }, template_name='list/tags.html', paginate_by=15)

def tag_export(request, slug):
    unslug = slug.replace('_', ' ')
    tag = get_object_or_404(Tag, name=unslug)
    qs = TaggedItem.objects.get_by_model(BlogEntry, tag).filter(date__lte = datetime.datetime.today()).order_by('-date')
    return render_to_response('list/export.html', RequestContext(request, {
        'object_list': qs[:5],
    }))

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

    def fixup_alternate(self):
        self.slug_field = 'alternate_slug'

    def fixup_underscore(self):
        self.kwargs['slug'] = self.kwargs['slug'].replace('-', '_')
        self.slug_field = 'slug'

    def fixup_multi_underscore(self):
        self.kwargs['slug'] = self.kwargs['slug'].replace('___', '_')
        self.slug_field = 'slug'

    def fix_broken_url(self):
        fixups = (
            self.fixup_alternate,
            self.fixup_underscore,
            self.fixup_multi_underscore,
        )

        for fixup in fixups:
            try:
                fixup()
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
