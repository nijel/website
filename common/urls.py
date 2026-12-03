from django.conf import settings
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import render
from django.urls import path, re_path
from django.utils.cache import patch_response_headers
from django.views.decorators.cache import never_cache
from django.views.generic import RedirectView
from django.views.static import serve


@never_cache
def health(request: HttpRequest) -> HttpResponse:
    return HttpResponse("ok\n", content_type="text/plain")


def legacy_media(
    request: HttpRequest, asset: str, *, content_type: str | None = None
) -> HttpResponse:
    site = settings.CIHAR_SITE
    roots = [
        settings.BASE_DIR / site / "static" / site,
        settings.BASE_DIR / "common" / "static" / "common",
    ]
    if site == "blog":
        roots.append(settings.MEDIA_ROOT)
    if any(part.startswith(".") for part in asset.split("/")):
        raise Http404
    for root in roots:
        try:
            response = serve(request, asset, document_root=root)
        except Http404:
            continue
        if content_type is not None and response.streaming:
            response["Content-Type"] = content_type
        return response
    raise Http404


def cached_legacy_media(request: HttpRequest, asset: str) -> HttpResponse:
    response = legacy_media(request, asset)
    patch_response_headers(response, cache_timeout=30 * 24 * 60 * 60)
    return response


def well_known(request, asset):
    if any(part.startswith(".") for part in asset.split("/")):
        raise Http404
    root = settings.BASE_DIR / "website" / "static" / "website" / "well-known"
    return serve(request, asset, document_root=root)


def collected_static(request, asset):
    return serve(request, asset, document_root=settings.STATIC_ROOT)


def permission_denied(request, exception):
    return render(request, "common/403.html", status=403)


def page_not_found(request, exception):
    return render(request, "common/404.html", status=404)


def server_error(request):
    return render(request, "common/500.html", status=500)


urlpatterns = [
    path("healthz", health),
    re_path(r"^search/?$", RedirectView.as_view(url="/", permanent=True)),
    path("favicon.ico", cached_legacy_media, {"asset": "favicon.ico"}),
    path("robots.txt", cached_legacy_media, {"asset": "robots.txt"}),
    path("media/<path:asset>", legacy_media),
    path("static/<path:asset>", collected_static),
]
