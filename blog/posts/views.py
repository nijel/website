from django.core.paginator import Paginator, InvalidPage, EmptyPage
from django.template import RequestContext
from django.shortcuts import render_to_response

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
        'paginator': paginator,
        'title': 'Weblog',
    }))
