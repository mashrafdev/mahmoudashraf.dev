from __future__ import annotations

from typing import TYPE_CHECKING

from django.conf import settings
from wagtail.models import Site

if TYPE_CHECKING:
    from django.http import HttpRequest


def get_site_name(request: HttpRequest) -> str:
    """Return the configured site name, falling back to the project default."""
    site = Site.find_for_request(request)
    site_name = getattr(site, "site_name", "") if site else ""
    return str(site_name or settings.WAGTAIL_SITE_NAME)


def page_meta(
    request: HttpRequest,
    *,
    title: str,
    description: str,
    noindex: bool = False,
    canonical: bool = False,
) -> dict[str, object]:
    """Build metadata context for routes that do not use a Wagtail SEO page."""
    site_name = get_site_name(request)
    return {
        "page_title": f"{title} — {site_name}",
        "page_description": description,
        "page_noindex": noindex,
        "page_canonical_url": request.build_absolute_uri() if canonical else "",
        "page_site_name": site_name,
    }
