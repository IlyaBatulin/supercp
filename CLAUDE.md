# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## Назначение проекта

Учебный проект для лабораторных работ (ЛР4, ЛР11). Симулирует систему контроля доступа к кластеру суперкомпьютера с двумя веб-интерфейсами (Flask и Django) и встроенной мониторинговой инфраструктурой на Prometheus.

---

## Команды разработки

### Установка зависимостей
```bash
pip install -r requirements.txt
```

### Запуск Django (основной интерфейс)
```bash
python manage.py migrate
python manage.py runserver 0.0.0.0:8000
```

### Запуск Flask (альтернативный интерфейс)
```bash
python web_app.py
```

### Интерактивный CLI
```bash
python main.py
```

### Тесты
```bash
pytest              # все тесты
pytest tests/test_main.py::test_successful_access  # один тест
```

### Мониторинг (Prometheus + Grafana)
```bash
cd lr11_monitoring && docker compose up -d
# Prometheus: http://localhost:9090
# Grafana:    http://localhost:3000
```

### Конфигурация окружения
```bash
cp .env.example .env   # затем заполнить значения
```

---

## Архитектура

### Ядро системы — `main.py`

Весь бизнес-логический слой сосредоточен здесь. Остальные модули — это только веб-обёртки поверх него.

- **Аутентификация**: `try_access(login, password, key)` → возвращает `(bool, reason_str)`.
- **Доступ к узлам**: `try_node_access(node, password)`.
- **Учётные данные** загружаются из переменных окружения через `issued_login()`, `issued_password()`, `access_key()`, `node_password(node)`.
- **Статистика**: изменяемый словарь `stats` (defaultdict) — передаётся между вызовами; сбрасывается через `new_stats()`.
- **Визуализация**: `build_charts(stats)` — генерирует 5 PNG-графиков через matplotlib.

Каталог узлов кластера определён в `main.py`:
```python
NODE_CATALOG = [("alpha", "Узел α — вычислительный"),
                ("beta",  "Узел β — вычислительный"),
                ("gamma", "Узел γ — хранилище")]
```

### Django-приложение

Два app-а с похожей функциональностью, живут рядом в одном проекте (`cont_sc_site/`):

| App | URL-префикс | Особенности |
|-----|-------------|-------------|
| `tasks` | `/` | Prometheus-метрики, основной интерфейс ЛР11 |
| `access_control` | `/access-control/` | Упрощённый интерфейс без метрик |

Каждый app хранит состояние сессии пользователя в `request.session` (Django sessions).

### Prometheus-метрики (`tasks/metrics.py` + `tasks/prometheus_middleware.py`)

Middleware автоматически считает HTTP-запросы. Явные метрики:
- `cluster_login_attempts_total` — лейбл `result` (success/failure)
- `cluster_node_access_attempts_total` — лейбл `node`
- `cluster_access_denied_total` — лейбл `reason`

Эндпоинт: `GET /metrics` (только для Django-приложения).

### Переменные окружения

Все секреты и настройки — через `.env` (см. `.env.example`). Django читает `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`. Логин/пароль/ключи кластера: `LAB_LOGIN`, `LAB_PASSWORD`, `SUPERCOMPUTER_ACCESS_KEY`, `NODE_PASSWORD_ALPHA/BETA/GAMMA`.

---

## Тесты

Тесты находятся в `tests/test_main.py` и покрывают только `main.py`. Они используют `new_stats()` для изоляции состояния между случаями. При передаче `stats` в `try_access` важно использовать `defaultdict(int)`, а не обычный `dict` — это проверяется отдельным тестом.

---

## Деплой на Replit

Точка входа: `scripts/deploy_replit.sh`. Устанавливает зависимости, применяет миграции и стартует Django на порту из `$PORT` (по умолчанию 8000).

---

## Вспомогательные скрипты (`scripts/`)

- `generate_lr4_report.py` / `generate_lr11_report.py` — генерация DOCX-отчётов для сдачи лаб.
- `check_login_env.py` — проверяет, что все переменные окружения заданы корректно.
- `generate_lr11_charts.py` — генерация графиков вне Django-контекста.
