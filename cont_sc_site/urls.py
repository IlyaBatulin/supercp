from __future__ import annotations

from django.contrib import admin
from django.http import HttpResponsePermanentRedirect
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("tasks.urls")),
    path(
        "access-control/",
        lambda r: HttpResponsePermanentRedirect("/admin-panel/"),
    ),
]
