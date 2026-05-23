from __future__ import annotations

from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="tasks_index"),
    path("metrics", views.metrics, name="metrics"),
]
