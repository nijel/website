from django.shortcuts import render
from django.http import Http404
from django.utils.translation import gettext as _, gettext_lazy
from django.conf import settings
import os
import glob
from website.software.data import PAGES, PROGRAMS, SCREENSHOTS
from django.views.generic.base import TemplateView


class WebTemplateView(TemplateView):
    page_title = ""

    def get_context_data(self, *args, **kwargs):
        context = super(WebTemplateView, self).get_context_data(*args, **kwargs)
        context["title"] = self.page_title
        return context


def index(request):
    return render(
        request,
        "website/software/index.html",
        {
            "programs": PROGRAMS,
            "title": gettext_lazy("Software"),
        },
    )


def page(request, software):
    try:
        page = PAGES[software]
    except KeyError:
        raise Http404("Page %s not found!" % software)

    if "template" in page:
        template = page["template"]
    else:
        template = "website/software/%s.html" % software

    if "title" in page:
        title = page["title"]
    else:
        title = software

    if "screenshot" in page:
        screenshot = {
            "link": "/software/%s/screenshots/" % software,
            "small": "website/screenshots/%s/tiny/%s" % (software, page["screenshot"]),
            "title": SCREENSHOTS["%s/%s" % (software, page["screenshot"])],
        }
    else:
        screenshot = None

    context = {
        "title": title,
        "screenshot": screenshot,
    }

    if "context" in page:
        context.update(page["context"](request))

    return render(request, template, context)


def screenshots(request, software):
    imgroot = settings.BASE_DIR / "website/static/website/screenshots" / software
    if not os.path.exists(imgroot):
        raise Http404("Screenshots %s not found!" % software)

    try:
        page = PAGES[software]
    except KeyError:
        raise Http404("Page %s not found!" % software)

    files = glob.glob(os.path.join(imgroot, "*.png"))
    filenames = [os.path.split(x)[1] for x in files]

    screenshots = []
    for name in filenames:
        try:
            title = SCREENSHOTS["%s/%s" % (software, name)]
        except KeyError:
            title = name

        screenshots.append(
            {
                "image_path": "website/screenshots/%s/%s" % (software, name),
                "small_image_path": "website/screenshots/%s/small/%s"
                % (software, name),
                "title": title,
            }
        )

    if "screenshots_title" in page:
        title = page["screenshots_title"]
    elif "title" in page:
        title = _("%s screenshots") % page["title"]

    return render(
        request,
        "website/software/screenshots.html",
        {
            "title": title,
            "screenshots": screenshots,
            "backlink": "/software/%s/" % software,
            "backtext": page["title"],
        },
    )
