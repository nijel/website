from django.core.paginator import Paginator, InvalidPage, EmptyPage
from django.template import RequestContext
from django.shortcuts import render_to_response, get_object_or_404
from django.views.generic.list_detail import object_list

from tagging.models import Tag,TaggedItem

from models import BlogEntry

def index(request):

    paginator = Paginator(BlogEntry.objects.all().order_by('-date'), 10, orphans = 1)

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

def entry(request, year, month, day, slug):
    entry = get_object_or_404(BlogEntry, slug = slug)

    return render_to_response('entry.html', RequestContext(request, {
        'object': entry,
        'title': entry.title,
    }))

def tag_detail(request, slug):
    unslug = slug.replace('_', ' ')
    tag = Tag.objects.get(name=unslug)
    qs = TaggedItem.objects.get_by_model(BlogEntry, tag).order_by('-date')
    return object_list(request, queryset=qs, extra_context={
            'tag': slug,
            'tags': Tag.objects.usage_for_model(BlogEntry),
            'title': 'Posts tagged by %s' % unslug,
            }, template_name='list/tags.html', paginate_by=15)


