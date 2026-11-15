from contextlib import suppress

from .base import *  # noqa: F403

AWS_QUERYSTRING_AUTH = False

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
    },
}


with suppress(ImportError):
    from .local import *  # type: ignore[import-not-found]  # noqa: F403
