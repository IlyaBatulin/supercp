"""Ограничение частоты попыток входа (защита от перебора)."""
from __future__ import annotations

import os

from django.core.cache import cache
from django.http import HttpRequest

from .audit import client_ip, log_access_event


def max_attempts() -> int:
    return int(os.environ.get("LOGIN_MAX_ATTEMPTS", "5"))


def lockout_seconds() -> int:
    return int(os.environ.get("LOGIN_LOCKOUT_SECONDS", "300"))


def _cache_key(request: HttpRequest) -> str:
    ip = client_ip(request) or "unknown"
    return f"supercp:login_lock:{ip}"


def is_login_locked(request: HttpRequest) -> tuple[bool, int]:
    """Возвращает (заблокирован, оставшиеся попытки)."""
    limit = max_attempts()
    if limit <= 0:
        return False, 0
    key = _cache_key(request)
    data = cache.get(key)
    if not data:
        return False, limit
    attempts = int(data.get("attempts", 0))
    if attempts >= limit:
        return True, 0
    return False, limit - attempts


def record_login_failure(request: HttpRequest, login: str, role: str) -> int:
    limit = max_attempts()
    if limit <= 0:
        return 0
    key = _cache_key(request)
    data = cache.get(key) or {"attempts": 0}
    data["attempts"] = int(data.get("attempts", 0)) + 1
    cache.set(key, data, lockout_seconds())
    remaining = max(0, limit - data["attempts"])
    if data["attempts"] >= limit:
        log_access_event(
            request,
            "login_locked",
            login=login,
            role=role,
            detail=f"Превышен лимит {limit} попыток на {lockout_seconds()} с",
        )
    return remaining


def clear_login_attempts(request: HttpRequest) -> None:
    cache.delete(_cache_key(request))
