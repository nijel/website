from django.utils import translation


class SiteLocaleMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        host = request.get_host()

        lang = host.split('.')[0]
        if len(lang) == 2:
            translation.activate(lang)
            request.LANGUAGE_CODE = translation.get_language()
        else:
            translation.activate('en')

        return self.get_response(request)
