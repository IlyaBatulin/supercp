#!/usr/bin/env python3
"""Проверка: какие логин/пароль/ключ видит приложение из .env."""
from pathlib import Path

import main as lab

login, password, key = lab._env_credentials()
print("Ожидаемые значения для входа на :8000:")
print(f"  LAB_LOGIN={login!r}")
print(f"  LAB_PASSWORD={password!r}")
print(f"  SUPERCOMPUTER_ACCESS_KEY={key!r}")
print(f"  .env файл: {(Path(__file__).resolve().parent.parent / '.env').exists()}")
