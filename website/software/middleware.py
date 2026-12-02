from django.utils import translation


class SiteLocaleMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        label = request.get_host().split(".", 1)[0]
        with translation.override("cs" if label == "cs" else "en"):
            request.LANGUAGE_CODE = translation.get_language()
            return self.get_response(request)
