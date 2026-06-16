"""Опциональная аутентификация студентов через Supabase (уникальные ключи)."""
from __future__ import annotations

import json
import os
import secrets
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass


@dataclass
class StudentRecord:
    login: str
    password: str
    access_key: str
    role: str  # user | admin
    fio: str
    source: str  # env | supabase


def supabase_enabled() -> bool:
    return bool(os.environ.get("SUPABASE_URL") and os.environ.get("SUPABASE_SERVICE_KEY"))


def _supabase_headers() -> dict[str, str]:
    key = os.environ.get("SUPABASE_SERVICE_KEY", "")
    return {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }


def _table() -> str:
    return os.environ.get("SUPABASE_STUDENTS_TABLE", "students")


def lookup_supabase(login: str, access_key: str, role: str) -> StudentRecord | None:
    if not supabase_enabled():
        return None
    base = os.environ.get("SUPABASE_URL", "").rstrip("/")
    query = urllib.parse.urlencode(
        {
            "login": f"eq.{login}",
            "access_key": f"eq.{access_key}",
            "role": f"eq.{role}",
            "active": "eq.true",
            "select": "login,password,access_key,role,fio",
        }
    )
    url = f"{base}/rest/v1/{_table()}?{query}"
    try:
        req = urllib.request.Request(url, headers=_supabase_headers())
        with urllib.request.urlopen(req, timeout=5.0) as resp:
            rows = json.loads(resp.read().decode("utf-8"))
        if not rows:
            return None
        row = rows[0]
        return StudentRecord(
            login=row["login"],
            password=row.get("password", ""),
            access_key=row["access_key"],
            role=row.get("role", "user"),
            fio=row.get("fio", ""),
            source="supabase",
        )
    except (urllib.error.URLError, KeyError, json.JSONDecodeError):
        return None


def verify_student(login: str, password: str, access_key: str, role: str) -> StudentRecord | None:
    """Проверка по роли: user и admin — разные наборы учётных данных."""
    role = (role or "user").strip().lower()
    if role not in ("user", "admin"):
        return None

    rec = lookup_supabase(login, access_key, role)
    if rec is not None:
        if rec.password and rec.password != password:
            return None
        return rec

    import main as lab

    if role == "admin":
        expected_login, expected_password, expected_key = lab._env_admin_credentials()
        fio = os.environ.get("ADMIN_FIO", "Администратор кластера")
    else:
        expected_login, expected_password, expected_key = lab._env_credentials()
        fio = os.environ.get("STUDENT_FIO", "")

    if login == expected_login and password == expected_password and access_key == expected_key:
        return StudentRecord(
            login=login,
            password=password,
            access_key=access_key,
            role=role,
            fio=fio,
            source="env",
        )
    return None


def generate_student_key() -> str:
    return f"scp-{secrets.token_hex(8)}"


def generate_admin_key() -> str:
    return f"scp-admin-{secrets.token_hex(8)}"


def supabase_schema_sql() -> str:
    return f"""-- Таблица студентов для SUPERCP (Supabase SQL Editor)
create table if not exists public.{_table()} (
  id uuid primary key default gen_random_uuid(),
  login text not null,
  password text not null,
  access_key text not null unique,
  role text not null default 'user' check (role in ('user', 'admin')),
  fio text,
  active boolean not null default true,
  created_at timestamptz not null default now(),
  unique (login, role)
);

-- Пользователь (студент)
-- insert into public.{_table()} (login, password, access_key, role, fio)
-- values ('student', 'lab123', 'scp-...', 'user', 'Батулин И.И.');

-- Администратор (отдельный логин и ключ!)
-- insert into public.{_table()} (login, password, access_key, role, fio)
-- values ('admin', 'AdminSecure-2026', 'scp-admin-...', 'admin', 'Администратор');
"""
