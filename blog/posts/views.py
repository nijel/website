from django.core.paginator import Paginator, InvalidPage, EmptyPage
from django.template import RequestContext
from django.shortcuts import render_to_response, get_object_or_404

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
