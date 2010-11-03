# Context processors
# -*- coding: UTF-8 -*-

from django.conf import settings

def translations(request):
    path = request.get_full_path()
    langs = []

    if settings.LANGUAGE_CODE != 'cs-cz':
        langs.append({'url': 'http://cs.cihar.com%s' % path, 'name': u'Česky'})

    if settings.LANGUAGE_CODE != 'en-us':
        langs.append({'url': 'http://cihar.com%s' % path, 'name': u'English'})

    return {'translations': langs}

