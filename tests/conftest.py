"""Pytest + Django bootstrap."""
from __future__ import annotations

import os

import django


def pytest_configure():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cont_sc_site.settings")
    django.setup()
