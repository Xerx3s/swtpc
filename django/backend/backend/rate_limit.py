"""Limits how often one visitor can log in or start expensive calculations.

The counters are kept separately in each gunicorn worker, so the real limit is
up to "number of workers" times higher.
"""

import time

from django.conf import settings
from django.core.cache import cache
from django.http import JsonResponse

# Start of the path: (requests, seconds). The first match counts.
LIMITS = {
    "/admin/login/": (5, 300),
    "/api-auth/login/": (5, 300),
    "/opt_": (10, 60),
    "/": (60, 60),
}


def client_address(request) -> str:
    # Behind the Cloudflare tunnel, all requests come from the same address.
    return request.headers.get("CF-Connecting-IP") or request.META.get("REMOTE_ADDR", "")


class RateLimitMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if settings.RATE_LIMIT and request.method == "POST" and self.is_exceeded(request):
            return JsonResponse({"detail": "Too many requests. Please try again later."}, status=429)
        return self.get_response(request)

    @staticmethod
    def is_exceeded(request) -> bool:
        prefix, (requests, seconds) = next(
            item for item in LIMITS.items() if request.path_info.startswith(item[0])
        )
        window = int(time.time() // seconds)
        key = f"rate:{prefix}:{window}:{hash(client_address(request))}"
        cache.add(key, 0, seconds)
        try:
            return cache.incr(key) > requests
        except ValueError:  # the entry has just expired
            return False
