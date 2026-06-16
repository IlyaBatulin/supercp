"""Контроль сессии: неактивность, абсолютный срок, заголовки безопасности."""
from __future__ import annotations

import os
import time

from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect

from .audit import log_access_event
from .metrics import SESSION_EVENTS


def idle_timeout_seconds() -> int:
    return int(os.environ.get("SESSION_IDLE_TIMEOUT_SECONDS", "3600"))


def absolute_max_seconds() -> int:
    return int(os.environ.get("SESSION_ABSOLUTE_MAX_SECONDS", "43200"))


def _skip_session_check(request: HttpRequest) -> bool:
    path = request.path
    if path.startswith("/static/"):
        return True
    if path in ("/metrics", "/metrics/"):
        return True
    return False


class SessionInactivityMiddleware:
    """Завершение сессии при неактивности и по абсолютному лимиту времени."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        if not _skip_session_check(request) and request.session.get("logged_in"):
            now = time.time()
            last = float(request.session.get("last_activity") or now)
            login_at = float(request.session.get("login_at") or now)
            idle_limit = idle_timeout_seconds()
            absolute_limit = absolute_max_seconds()

            expired_reason = ""
            if now - last > idle_limit:
                expired_reason = "idle"
            elif absolute_limit > 0 and now - login_at > absolute_limit:
                expired_reason = "absolute"

            if expired_reason:
                login = request.session.get("user_login", "")
                role = "admin" if request.session.get("is_admin") else "user"
                event = (
                    "session_expired"
                    if expired_reason == "idle"
                    else "session_absolute"
                )
                log_access_event(
                    request,
                    event,
                    login=str(login),
                    role=role,
                    detail=(
                        f"Неактивность > {idle_limit // 60} мин"
                        if expired_reason == "idle"
                        else f"Сессия > {absolute_limit // 3600} ч"
                    ),
                )
                SESSION_EVENTS.labels(reason=expired_reason).inc()
                request.session.flush()
                request.session["session_expired"] = expired_reason
                request.session.modified = True
                return redirect("tasks_index")

            request.session["last_activity"] = now
            request.session.modified = True

        return self.get_response(request)


class SecurityHeadersMiddleware:
    """Дополнительные HTTP-заголовки (учебный hardening)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        response = self.get_response(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("Referrer-Policy", "same-origin")
        response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
        return response
