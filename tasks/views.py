from __future__ import annotations

import logging
import os
import time
from typing import Any

from django import get_version
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET

import main as lab

from .audit import log_access_event, recent_audit
from .login_guard import clear_login_attempts, is_login_locked, max_attempts, record_login_failure
from .metrics import DENY_REASONS, LOGIN_ATTEMPTS, NODE_ACCESS, NODE_REACHABLE, init_app_info, metrics_payload
from .monitoring_status import monitoring_snapshot
from .node_servers import probe_all_nodes
from .security_middleware import absolute_max_seconds, idle_timeout_seconds
from .student_auth import (
    generate_admin_key,
    generate_student_key,
    supabase_enabled,
    supabase_schema_sql,
    verify_student,
)

LOG = logging.getLogger("lab.django.tasks")
init_app_info(get_version())


def _plain_stats(stats: dict[str, Any]) -> dict[str, Any]:
    return {
        "granted": int(stats.get("granted", 0)),
        "denied": int(stats.get("denied", 0)),
        "deny_reasons": dict(stats.get("deny_reasons", {})),
        "node_selections": dict(stats.get("node_selections", {})),
        "node_access_granted": dict(stats.get("node_access_granted", {})),
        "node_access_denied_by_node": dict(stats.get("node_access_denied_by_node", {})),
        "node_access_denied_reasons": dict(stats.get("node_access_denied_reasons", {})),
    }


def _session_stats(request: HttpRequest) -> dict[str, Any]:
    raw_stats = request.session.get("stats")
    if isinstance(raw_stats, dict):
        return _plain_stats(raw_stats)
    return _plain_stats(lab.new_stats())


def _save_stats(request: HttpRequest, stats: dict[str, Any]) -> None:
    request.session["stats"] = _plain_stats(stats)
    request.session.modified = True


def _require_login(request: HttpRequest) -> HttpResponse | None:
    if not request.session.get("logged_in"):
        return redirect("tasks_index")
    return None


def _require_admin(request: HttpRequest) -> HttpResponse | None:
    redir = _require_login(request)
    if redir:
        return redir
    if not request.session.get("is_admin"):
        return redirect("nodes")
    return None


def _authenticate(
    login: str, password: str, key: str, role: str, stats: dict[str, Any]
) -> bool:
    rec = verify_student(login, password, key, role)
    if rec:
        LOG.info("access_granted user=%s source=%s role=%s", login, rec.source, rec.role)
        stats["granted"] = int(stats.get("granted", 0)) + 1
        return True
    lab.try_access(LOG, login, password, key, stats)
    return False


def _update_node_metrics(probes: list[dict[str, Any]]) -> None:
    for p in probes:
        node = p["node_id"]
        if not p.get("configured"):
            NODE_REACHABLE.labels(node=node).set(-1)
        elif p.get("reachable"):
            NODE_REACHABLE.labels(node=node).set(1)
        else:
            NODE_REACHABLE.labels(node=node).set(0)


def _admin_context() -> dict[str, Any]:
    return {
        "student_fio": os.environ.get("STUDENT_FIO", "Батулин И.И."),
        "django_version": get_version(),
        "description_vars": [
            "LAB_LOGIN",
            "LAB_PASSWORD",
            "SUPERCOMPUTER_ACCESS_KEY",
            "ADMIN_LOGIN",
            "ADMIN_PASSWORD",
            "ADMIN_ACCESS_KEY",
            "ADMIN_FIO",
            "NODE_PASSWORD_ALPHA",
            "NODE_PASSWORD_BETA",
            "NODE_PASSWORD_GAMMA",
            "NODE_ALPHA_HOST",
            "NODE_BETA_HOST",
            "NODE_GAMMA_HOST",
            "SUPABASE_URL",
            "SUPABASE_SERVICE_KEY",
            "SUPABASE_STUDENTS_TABLE",
            "SUPABASE_AUDIT_TABLE",
            "SUPABASE_AUDIT_ENABLED",
            "PROMETHEUS_URL",
            "GRAFANA_URL",
            "PORT",
            "SESSION_IDLE_TIMEOUT_SECONDS",
            "SESSION_ABSOLUTE_MAX_SECONDS",
            "LOGIN_MAX_ATTEMPTS",
            "LOGIN_LOCKOUT_SECONDS",
            "AUDIT_LOG_ENABLED",
        ],
    }


NODE_DETAILS: dict[str, dict[str, Any]] = {
    "alpha": {
        "purpose": "Высокопроизводительные расчёты и запуск CPU-нагруженных учебных задач.",
        "cpu": "8 vCPU",
        "ram": "16 GB RAM",
        "storage": "80 GB NVMe",
        "security": "изолированная рабочая зона, пароль узла, аудит входов",
        "tags": ["compute", "cpu", "sandbox"],
    },
    "beta": {
        "purpose": "Параллельные эксперименты, тестирование алгоритмов и резервная вычислительная очередь.",
        "cpu": "4 vCPU",
        "ram": "8 GB RAM",
        "storage": "50 GB SSD",
        "security": "отдельный пароль узла, ограничение доступа по роли пользователя",
        "tags": ["parallel", "test", "reserve"],
    },
    "gamma": {
        "purpose": "Хранилище результатов, логов, артефактов расчётов и мониторинговых выгрузок.",
        "cpu": "2 vCPU",
        "ram": "4 GB RAM",
        "storage": "200 GB SSD",
        "security": "контроль целостности данных, раздельный доступ к хранилищу",
        "tags": ["storage", "logs", "archive"],
    },
}


def _security_context() -> dict[str, Any]:
    idle = idle_timeout_seconds()
    absolute = absolute_max_seconds()
    return {
        "security_idle_minutes": idle // 60,
        "security_absolute_hours": absolute // 3600 if absolute else 0,
        "security_login_max_attempts": max_attempts(),
    }


def _establish_session(request: HttpRequest, login: str, role: str) -> None:
    """Новая сессия после входа (защита от fixation)."""
    request.session.cycle_key()
    now = time.time()
    request.session["logged_in"] = True
    request.session["is_admin"] = role == "admin"
    request.session["user_login"] = login.strip()
    request.session["login_at"] = now
    request.session["last_activity"] = now
    request.session.modified = True
    clear_login_attempts(request)


def _logout_session(request: HttpRequest, login: str = "", role: str = "") -> None:
    log_access_event(request, "logout", login=login, role=role, detail="Явный выход")
    request.session.flush()


def _session_expired_message(request: HttpRequest) -> tuple[str, str]:
    reason = request.session.pop("session_expired", None)
    if reason == "idle":
        mins = idle_timeout_seconds() // 60
        return (
            f"Сессия завершена: неактивность более {mins} мин. Войдите снова.",
            "warning",
        )
    if reason == "absolute":
        hrs = absolute_max_seconds() // 3600
        return (
            f"Сессия завершена: превышен лимит {hrs} ч. Войдите снова.",
            "warning",
        )
    if reason == "csrf":
        return (
            "Форма устарела после перезапуска или входа в другой вкладке. Обновите страницу и войдите снова.",
            "warning",
        )
    return "", "info"


def csrf_failure(request: HttpRequest, reason: str = "") -> HttpResponse:
    """Понятная реакция на устаревший CSRF-токен после перезапуска/старой вкладки."""
    login = str(request.session.get("user_login", ""))
    role = "admin" if request.session.get("is_admin") else "user"
    log_access_event(
        request,
        "csrf_fail",
        login=login,
        role=role,
        detail=reason or "CSRF token incorrect",
    )
    request.session.flush()
    request.session["session_expired"] = "csrf"
    request.session.modified = True
    return redirect("tasks_index")


def index(request: HttpRequest) -> HttpResponse:
    if request.session.get("logged_in"):
        if request.session.get("is_admin"):
            return redirect("admin_panel")
        return redirect("nodes")

    stats = _session_stats(request)
    message = ""
    message_type = "info"
    expired_msg, expired_type = _session_expired_message(request)
    if expired_msg:
        message = expired_msg
        message_type = expired_type

    if request.method == "POST":
        role = (request.POST.get("role") or "user").strip().lower()
        login = request.POST.get("login", "")
        password = request.POST.get("password", "")
        key = request.POST.get("key", "")

        locked, _remaining = is_login_locked(request)
        if locked:
            LOGIN_ATTEMPTS.labels(result="denied").inc()
            DENY_REASONS.labels(reason="login_rate_limited").inc()
            message = (
                f"Слишком много попыток входа. Подождите несколько минут "
                f"(лимит {max_attempts()} попыток)."
            )
            message_type = "danger"
        else:
            ok = _authenticate(login, password, key, role, stats)
            LOGIN_ATTEMPTS.labels(result="granted" if ok else "denied").inc()
            _save_stats(request, stats)

            if ok:
                _establish_session(request, login, role)
                log_access_event(
                    request,
                    "login_ok",
                    login=login.strip(),
                    role=role,
                    detail="Трёхфакторная аутентификация",
                )
                if role == "admin":
                    return redirect("admin_panel")
                return redirect("nodes")

            remaining = record_login_failure(request, login, role)
            log_access_event(
                request,
                "login_fail",
                login=login.strip(),
                role=role,
                detail=f"Неверные данные, осталось попыток: {remaining}",
            )
            DENY_REASONS.labels(reason="login_failed").inc()
            message = "Доступ запрещён. Проверьте данные."
            if remaining and remaining < max_attempts():
                message += f" Осталось попыток: {remaining}."
            message_type = "danger"

    return render(
        request,
        "tasks/login.html",
        {
            "message": message,
            "message_type": message_type,
            **_security_context(),
        },
    )


def nodes(request: HttpRequest) -> HttpResponse:
    redir = _require_login(request)
    if redir:
        return redir
    if request.session.get("is_admin"):
        return redirect("admin_panel")

    stats = _session_stats(request)
    message = ""
    message_type = "info"
    node_probes = probe_all_nodes()
    _update_node_metrics(node_probes)

    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "logout":
            _logout_session(
                request,
                str(request.session.get("user_login", "")),
                "user",
            )
            return redirect("tasks_index")
        if action == "node":
            node_id = (request.POST.get("node_id") or "").strip().lower()
            lab.record_node_selection(stats, node_id)
            ok = lab.try_node_access(LOG, node_id, request.POST.get("node_password", ""), stats)
            NODE_ACCESS.labels(
                node=node_id or "unknown",
                result="granted" if ok else "denied",
            ).inc()
            if ok:
                probe = next((p for p in node_probes if p["node_id"] == node_id), None)
                extra = ""
                if probe and probe.get("configured"):
                    extra = (
                        f" Сервер {probe['endpoint']} — "
                        f"{'online' if probe.get('reachable') else 'offline'}."
                    )
                log_access_event(
                    request,
                    "node_ok",
                    login=str(request.session.get("user_login", "")),
                    role="user",
                    node=node_id,
                    detail="Доступ к контейнеру разрешён",
                )
                message = f"Контейнер «{node_id}» — доступ разрешён.{extra}"
                message_type = "success"
            else:
                log_access_event(
                    request,
                    "node_fail",
                    login=str(request.session.get("user_login", "")),
                    role="user",
                    node=node_id or "?",
                    detail="Неверный пароль узла",
                )
                DENY_REASONS.labels(reason="node_access_denied").inc()
                message = f"Контейнер «{node_id or '?'}» — доступ запрещён."
                message_type = "danger"
            _save_stats(request, stats)

    node_probes_map = {p["node_id"]: p for p in node_probes}
    node_cards = [
        {
            "id": nid,
            "title": title,
            "details": NODE_DETAILS.get(nid, {}),
            "probe": node_probes_map.get(
                nid,
                {
                    "configured": False,
                    "reachable": None,
                    "endpoint": "—",
                },
            ),
        }
        for nid, title in lab.NODE_CATALOG
    ]

    return render(
        request,
        "tasks/nodes.html",
        {
            "node_cards": node_cards,
            "message": message,
            "message_type": message_type,
            "user_login": request.session.get("user_login", ""),
            **_security_context(),
        },
    )


def admin_panel(request: HttpRequest) -> HttpResponse:
    redir = _require_admin(request)
    if redir:
        return redir

    stats = _session_stats(request)
    message = ""
    message_type = "info"
    monitoring = monitoring_snapshot()
    node_probes = probe_all_nodes()
    _update_node_metrics(node_probes)

    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "logout":
            _logout_session(
                request,
                str(request.session.get("user_login", "")),
                "admin",
            )
            return redirect("tasks_index")
        elif action == "reset":
            _logout_session(
                request,
                str(request.session.get("user_login", "")),
                "admin",
            )
            return redirect("tasks_index")
        elif action == "probe_nodes":
            node_probes = probe_all_nodes()
            _update_node_metrics(node_probes)
            message = "Проверка серверов узлов выполнена."
            message_type = "info"
        elif action == "node":
            node_id = (request.POST.get("node_id") or "").strip().lower()
            lab.record_node_selection(stats, node_id)
            ok = lab.try_node_access(LOG, node_id, request.POST.get("node_password", ""), stats)
            NODE_ACCESS.labels(
                node=node_id or "unknown",
                result="granted" if ok else "denied",
            ).inc()
            if ok:
                log_access_event(
                    request,
                    "node_ok",
                    login=str(request.session.get("user_login", "")),
                    role="admin",
                    node=node_id,
                    detail="Тест доступа к узлу",
                )
                message = f"Узел {node_id}: доступ разрешён."
                message_type = "success"
            else:
                log_access_event(
                    request,
                    "node_fail",
                    login=str(request.session.get("user_login", "")),
                    role="admin",
                    node=node_id or "?",
                    detail="Неверный пароль узла",
                )
                DENY_REASONS.labels(reason="node_access_denied").inc()
                message = f"Узел {node_id or '?'}: доступ запрещён."
                message_type = "danger"
            _save_stats(request, stats)

    ctx = {
        "message": message,
        "message_type": message_type,
        "nodes": lab.NODE_CATALOG,
        "stats_table": lab.format_tables(_plain_stats(stats)),
        "user_login": request.session.get("user_login", ""),
        "monitoring": monitoring,
        "node_probes": node_probes,
        "supabase_enabled": supabase_enabled(),
        "supabase_schema": supabase_schema_sql(),
        "sample_student_key": generate_student_key(),
        "sample_admin_key": generate_admin_key(),
        "audit_log": recent_audit(40),
        **_admin_context(),
        **_security_context(),
    }
    return render(request, "tasks/admin_panel.html", ctx)


def panel(request: HttpRequest) -> HttpResponse:
    """Старый URL — редирект на admin-panel."""
    return redirect("admin_panel")


@require_GET
def admin_api_status(request: HttpRequest) -> HttpResponse:
    redir = _require_admin(request)
    if redir:
        return redir
    probes = probe_all_nodes()
    _update_node_metrics(probes)
    return JsonResponse(
        {
            "monitoring": monitoring_snapshot(),
            "node_probes": probes,
            "supabase_enabled": supabase_enabled(),
        }
    )


@require_GET
def metrics(request: HttpRequest) -> HttpResponse:
    """Эндпоинт /metrics для Prometheus (ЛР11)."""
    body, content_type = metrics_payload()
    return HttpResponse(body, content_type=content_type)
