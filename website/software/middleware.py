from django.utils import translation


class SiteLocaleMiddleware(object):
    def process_request(self, request):
        host = request.get_host()

        lang = host.split('.')[0]
        if len(lang) == 2:
            translation.activate(lang)
            request.LANGUAGE_CODE = translation.get_language()
        else:
            translation.activate('en')
