from urllib.parse import quote

from django.http import HttpRequest, HttpResponsePermanentRedirect
from django.urls import re_path
from django.utils.http import escape_leading_slashes


def legacy_redirect(
    request: HttpRequest, destination: str, suffix: str = ""
) -> HttpResponsePermanentRedirect:
    location = escape_leading_slashes(
        destination + quote(suffix, safe="/:@!$&'()*+,;=")
    )
    if query := request.META.get("QUERY_STRING"):
        location += f"?{query}"
    return HttpResponsePermanentRedirect(location)


# Keep the Nginx rule order so specific legacy URLs win over prefix redirects.
REDIRECTS = (
    (r"^software/enca/doc(?:/(?P<suffix>.*))?$", "https://ossrevival.org/enca/"),
    (r"^software/photo-uploader/doc(?:/.*)?$", "/software/photo-uploader/"),
    (r"^publications/publications$", "/publications/"),
    (r"^publications/(?P<suffix>publications/.*)$", "/"),
    (r"^(?P<suffix>.*)index.php$", "/"),
    (r"^gammu/report.*", "https://wammu.eu/support/bugs/"),
    (r"^gammu/python.*", "https://wammu.eu/python-gammu/"),
    (r"^gammu/support.*", "https://wammu.eu/support/"),
    (r"^gammu/phonedb(?P<suffix>.*)$", "https://wammu.eu/phones"),
    (r"^gammu/gammu.xml", "https://wammu.eu/api/pad/gammu.xml"),
    (r"^api/pad/gammu.xml", "https://wammu.eu/api/pad/gammu.xml"),
    (r"^gammu/gammu.doap", "https://wammu.eu/api/doap/gammu.xml"),
    (r"^gammu/api.*", "https://wammu.eu/docs/manual/c/"),
    (r"^gammu/gammu.1.html", "https://wammu.eu/docs/manual/gammu/index.html"),
    (r"^gammu.*", "https://wammu.eu/gammu/"),
    (r"^wammu.*", "https://wammu.eu/wammu/"),
    (r"^phpMyAdmin.*", "https://cihar.com/software/phpmyadmin/"),
    (r"^misc/win/codeconv/$", "https://cihar.com/software/codeconv/"),
    (r"^codeconv-source/$", "https://cihar.com/software/codeconv/"),
    (r"^misc/win/codeconv/(?P<suffix>.*)$", "https://dl.cihar.com/codeconv/"),
    (r"^misc/.*$", "https://cihar.com/software/"),
    (r"^patches/.*$", "https://cihar.com/software/"),
    (r"^debian.*$", "https://cihar.com/software/debian/"),
    (r"^packtest.*$", "https://packtest.cihar.com/"),
    (r"^alcatel/main.php$", "https://cihar.com/publications/misc/"),
    (r"^alcatel/main.php/page6.en.html$", "https://cihar.com/software/alcasync/"),
    (r"^alcatel/main.php/page6.cs.html$", "https://cs.cihar.com/software/alcasync/"),
    (r"^alcatel/.*\.en\..*$", "https://cihar.com/software/kalcatel/"),
    (r"^alcatel/.*\.cs\..*$", "https://cs.cihar.com/software/kalcatel/"),
    (r"^alcatel.*$", "https://cihar.com/software/kalcatel/"),
    (r"^diva.*$", "https://cihar.com/software/diva/"),
    (r"^photos.*$", "https://photos.cihar.com/"),
    (r"^ads.*$", "https://cihar.com/donate/"),
    (r"^software/winexit/WinExit.zip$", "https://dl.cihar.com/misc/win/WinExit.zip"),
    (r"^software/slovnik/stardict-1.png", "https://cihar.com/software/slovnik/"),
)

urlpatterns = [
    re_path(pattern, legacy_redirect, {"destination": destination})
    for pattern, destination in REDIRECTS
]
