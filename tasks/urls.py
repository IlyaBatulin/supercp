from __future__ import annotations

from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="tasks_index"),
    path("nodes/", views.nodes, name="nodes"),
    path("admin-panel/", views.admin_panel, name="admin_panel"),
    path("admin-panel/api/status/", views.admin_api_status, name="admin_api_status"),
    path("panel/", views.panel, name="panel"),
    path("metrics", views.metrics, name="metrics"),
]
