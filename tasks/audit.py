"""Запись событий безопасности в SQLite и метрики."""
from __future__ import annotations

import json
import logging
import os
import urllib.error
import urllib.request
from typing import Any

from django.http import HttpRequest

LOG = logging.getLogger("lab.django.security")


def audit_enabled() -> bool:
    return os.environ.get("AUDIT_LOG_ENABLED", "1") == "1"


def _supabase_audit_enabled() -> bool:
    return (
        os.environ.get("SUPABASE_AUDIT_ENABLED", "1") == "1"
        and bool(os.environ.get("SUPABASE_URL"))
        and bool(os.environ.get("SUPABASE_SERVICE_KEY"))
    )


def _supabase_audit_table() -> str:
    return os.environ.get("SUPABASE_AUDIT_TABLE", "access_audit")


def _write_supabase_audit(
    event_type: str,
    *,
    login: str,
    role: str,
    node: str,
    ip: str | None,
    detail: str,
) -> None:
    if not _supabase_audit_enabled():
        return
    base = os.environ.get("SUPABASE_URL", "").rstrip("/")
    key = os.environ.get("SUPABASE_SERVICE_KEY", "")
    table = _supabase_audit_table()
    url = f"{base}/rest/v1/{table}"
    payload_full = {
        "event_type": event_type,
        "login": login[:128],
        "role": role[:16],
        "node": node[:32],
        "ip_address": (ip or "")[:64],
        "detail": detail[:512],
        "success": not event_type.endswith("fail") and event_type != "login_locked",
    }
    payload_min = {
        "event_type": event_type,
        "login": login[:128],
        "role": role[:16],
        "detail": detail[:512],
    }
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": "return=minimal",
    }

    for payload in (payload_full, payload_min):
        req = urllib.request.Request(
            url,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=4.0):
                return
        except urllib.error.HTTPError as exc:
            # Если схема таблицы не совпадает, попробуем упрощённый payload.
            body = exc.read().decode("utf-8", errors="replace")
            LOG.warning("audit_supabase_http_error: %s %s", exc.code, body[:240])
        except Exception as exc:  # noqa: BLE001
            LOG.warning("audit_supabase_write_failed: %s", exc)
            return


def client_ip(request: HttpRequest) -> str | None:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip() or None
    remote = request.META.get("REMOTE_ADDR")
    return remote or None


def user_agent(request: HttpRequest) -> str:
    return (request.META.get("HTTP_USER_AGENT") or "")[:512]


def log_access_event(
    request: HttpRequest,
    event_type: str,
    *,
    login: str = "",
    role: str = "",
    node: str = "",
    detail: str = "",
) -> None:
    ip = client_ip(request)
    ua = user_agent(request)
    LOG.info(
        "audit event=%s login=%s role=%s node=%s ip=%s detail=%s",
        event_type,
        login,
        role,
        node,
        ip,
        detail,
    )
    if not audit_enabled():
        return
    try:
        from .models import AccessAuditLog

        AccessAuditLog.objects.create(
            event_type=event_type,
            login=login[:128],
            role=role[:16],
            node=node[:32],
            ip_address=ip,
            user_agent=ua,
            detail=detail[:512],
        )
    except Exception as exc:  # noqa: BLE001
        LOG.warning("audit_db_write_failed: %s", exc)
    _write_supabase_audit(
        event_type,
        login=login,
        role=role,
        node=node,
        ip=ip,
        detail=detail,
    )


def recent_audit(limit: int = 50) -> list[dict[str, Any]]:
    if not audit_enabled():
        return []
    try:
        from .models import AccessAuditLog

        rows = AccessAuditLog.objects.all()[:limit]
        return [
            {
                "timestamp": r.timestamp,
                "event_type": r.event_type,
                "event_label": r.get_event_type_display(),
                "login": r.login,
                "role": r.role,
                "node": r.node,
                "ip_address": r.ip_address,
                "detail": r.detail,
            }
            for r in rows
        ]
    except Exception:
        return []
