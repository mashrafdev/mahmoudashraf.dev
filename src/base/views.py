from django.http import HttpResponse
from django.shortcuts import render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_GET

from src.base.models import DummyPage
from src.base.seo import page_meta

robots_txt_content = """\
User-agent: *
Sitemap: https://mahmoudashraf.dev/sitemap.xml/
"""


@require_GET
def robots_txt(_):
    return HttpResponse(robots_txt_content, content_type="text/plain")


def error_404_view(request, exception=None):
    page = DummyPage(
        title=_("Page not found"),
        seo_title=_("404 – Page not found"),
    )

    context = {
        "page": page,
        **page_meta(
            request,
            title=_("404 – Page not found"),
            description=_(
                "The page you were looking for doesn't exist or has been moved. "
                "Go back home or search the site."
            ),
            noindex=True,
        ),
    }

    return render(request, "404.html", context, status=404)


def error_500_view(request, exception=None):
    return render(request, "500.html", status=500)
