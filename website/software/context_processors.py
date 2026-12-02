# Context processors
# -*- coding: UTF-8 -*-

from django.utils.translation import get_language

def translations(request):
    path = request.get_full_path()
    langs = []

    lang = get_language()

    if lang != 'cs':
        langs.append({'url': 'https://cs.cihar.com%s' % path, 'name': u'Česky'})

    if lang != 'en':
        langs.append({'url': 'https://cihar.com%s' % path, 'name': u'English'})

    return {'translations': langs}

