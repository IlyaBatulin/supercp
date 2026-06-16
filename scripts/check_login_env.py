#!/usr/bin/env python3
"""Проверка учётных данных пользователя и администратора из .env."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import main as lab  # noqa: E402

user = lab._env_credentials()
admin = lab._env_admin_credentials()
print("Пользователь (роль «Пользователь»):")
print(f"  LAB_LOGIN={user[0]!r}")
print(f"  LAB_PASSWORD={user[1]!r}")
print(f"  SUPERCOMPUTER_ACCESS_KEY={user[2]!r}")
print()
print("Администратор (роль «Администратор»):")
print(f"  ADMIN_LOGIN={admin[0]!r}")
print(f"  ADMIN_PASSWORD={admin[1]!r}")
print(f"  ADMIN_ACCESS_KEY={admin[2]!r}")
print(f"\n.env файл: {(ROOT / '.env').exists()}")
