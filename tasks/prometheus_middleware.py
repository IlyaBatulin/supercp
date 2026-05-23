from __future__ import annotations

import time

from django.http import HttpRequest, HttpResponse

from .metrics import HTTP_REQUESTS, REQUEST_LATENCY


class PrometheusMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        if request.path == "/metrics":
            return self.get_response(request)

        start = time.perf_counter()
        response = self.get_response(request)
        elapsed = time.perf_counter() - start
        endpoint = request.path[:64] or "/"
        status = str(response.status_code)
        HTTP_REQUESTS.labels(request.method, endpoint, status).inc()
        REQUEST_LATENCY.labels(request.method, endpoint).observe(elapsed)
        return response
