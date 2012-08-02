from django.core.paginator import Paginator
from django.template import RequestContext, loader
from django.shortcuts import render_to_response, get_object_or_404
from django.views.generic.list_detail import object_list
from django.http import HttpResponsePermanentRedirect, HttpResponseForbidden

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
    try:
        blog = BlogEntry.objects.get(slug = path)
        return HttpResponsePermanentRedirect('%s?utm_source=phpmyadmin.cz&utm_keyword=%s' % (blog.get_absolute_url(), path))
    except:
        return HttpResponsePermanentRedirect('/archives/phpmyadmin/?lang=cs_CZ&utm_source=phpmyadmin.cz')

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
