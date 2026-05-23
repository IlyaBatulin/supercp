#!/usr/bin/env python3
"""Проверка: какие логин/пароль/ключ видит приложение из .env."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import main as lab  # noqa: E402

login, password, key = lab._env_credentials()
print("Ожидаемые значения для входа на :8000:")
print(f"  LAB_LOGIN={login!r}")
print(f"  LAB_PASSWORD={password!r}")
print(f"  SUPERCOMPUTER_ACCESS_KEY={key!r}")
print(f"  .env файл: {(ROOT / '.env').exists()}")
