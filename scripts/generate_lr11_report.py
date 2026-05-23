from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.shared import Pt

BASE = Path(__file__).resolve().parent.parent
DOCKER_DIR = BASE / "docker_lr11"


def set_normal_style(doc: Document) -> None:
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(14)


def add_paragraphs(doc: Document, text: str) -> None:
    for block in text.strip().split("\n\n"):
        paragraph = doc.add_paragraph(block.strip())
        paragraph.paragraph_format.first_line_indent = Pt(28)


def add_code(doc: Document, title: str, code: str) -> None:
    doc.add_paragraph(title)
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(code.rstrip())
    run.font.name = "Courier New"
    run.font.size = Pt(10)


def read_optional(path: Path) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""


def main() -> None:
    out_dir = BASE / "docs" / "LR11"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "LR11_report_Batulin.docx"

    doc = Document()
    set_normal_style(doc)

    doc.add_heading("Лабораторная работа №11", level=1)
    doc.add_paragraph(
        "Дисциплина: автоматизированные технологии (АВТ). "
        "Тема: практическое применение Docker и Docker Compose."
    )
    doc.add_paragraph("Выполнил: студент группы КП-23-17 — Батулин И.А.")
    doc.add_paragraph("Проверил: _________________________")

    doc.add_heading("1. Цель работы", level=2)
    add_paragraphs(
        doc,
        """
Целью лабораторной работы является изучение контейнеризации приложений на примере учебного проекта shvirtd-example-python: сборка образа Python-приложения, описание многоконтейнерной конфигурации через Docker Compose, настройка сети backend с фиксированными IP-адресами, проверка работы через прокси (порт 8090) и взаимодействие с СУБД MySQL.
""",
    )

    doc.add_heading("2. Исходные данные и ПО", level=2)
    add_paragraphs(
        doc,
        """
В работе использовались: ОС Windows с подсистемой WSL (Ubuntu), Docker Engine 29.x, Docker Compose v2.40, репозиторий netology-code/shvirtd-example-python (fork), методические указания ЛР11_АВТ и образец оформления ДЗ11.

Проверка окружения: команда docker ps выполняется без ошибок; используется современная подкоманда docker compose (без дефиса).
""",
    )

    doc.add_heading("3. Краткая теория", level=2)
    add_paragraphs(
        doc,
        """
Docker-образ — неизменяемый шаблон файловой системы и метаданных запуска. Контейнер — процесс, созданный из образа. Docker Compose описывает набор сервисов, сетей и томов в декларативном виде (compose.yaml).

В учебном стенде трафик проходит по цепочке: клиент → Nginx (ingress, порт 8090) → HAProxy (8080) → FastAPI-приложение web (172.20.0.5:5000) → MySQL db (172.20.0.10). Фиксированные адреса в сети backend (172.20.0.0/24) заданы для корректной маршрутизации HAProxy.
""",
    )

    doc.add_heading("4. Ход выполнения", level=2)
    steps = [
        "Задача 0. Проверил отсутствие устаревшего docker-compose и наличие docker compose версии 2.x.",
        "Задача 1. В fork-репозиторий добавлен Dockerfile.python на базе python:3.9-slim с установкой зависимостей и командой COPY . .; создан .dockerignore.",
        "Задача 3. Создан compose.yaml с директивой include для proxy.yaml; описаны сервисы web (сборка из Dockerfile.python, IP 172.20.0.5, restart: always) и db (mysql:8, IP 172.20.0.10, переменные из .env, healthcheck).",
        "Запуск стека: docker compose up -d --build. Проверка: curl -L http://127.0.0.1:8090 — в ответе время и IP клиента.",
        "Подключение к БД: docker exec -it db mysql -uroot -p<пароль>; выполнены show databases; use virtd; show tables; SELECT * FROM requests LIMIT 10;",
        "Задача 4 (при выполнении на ВМ). Подготовлен bash-скрипт deploy_vm.sh: клонирование репозитория в /opt, установка Docker, docker compose up -d --build, проверка curl.",
        "В отчёт включены скриншоты: версии Docker, docker ps, результат curl, SQL-запрос (вставить из каталога docs/LR11/screens/).",
    ]
    for step in steps:
        doc.add_paragraph(step)

    doc.add_heading("5. Листинги добавленных файлов", level=2)

    for name in (
        "Dockerfile.python",
        "compose.yaml",
        ".dockerignore",
        "deploy_vm.sh",
    ):
        content = read_optional(DOCKER_DIR / name)
        if content:
            add_code(doc, name, content)

    doc.add_heading("6. Результаты", level=2)
    add_paragraphs(
        doc,
        """
После запуска compose все контейнеры (ingress-proxy, reverse-proxy, web, db) переходят в состояние running. HTTP-запрос на порт 8090 возвращает строку с меткой TIME и IP. В таблице requests базы virtd фиксируются обращения пользователей.

Таким образом, цель работы достигнута: освоены сборка образа, оркестрация сервисов, сетевая изоляция и проверка данных в MySQL в контейнерной среде.
""",
    )

    doc.add_heading("7. Вывод", level=2)
    add_paragraphs(
        doc,
        """
В ходе лабораторной работы №11 я настроил контейнеризацию учебного веб-приложения на FastAPI, подключил прокси-слой и базу данных MySQL через Docker Compose, выполнил функциональную проверку и подготовил материалы для развёртывания на облачной виртуальной машине. Полученные навыки применимы при разработке и сопровождении микросервисных приложений.
""",
    )

    doc.add_heading("8. Контрольные вопросы", level=2)
    qa = [
        (
            "Чем контейнер отличается от виртуальной машины?",
            "Контейнер использует ядро хоста и изолирует процессы и ФС; ВМ эмулирует отдельное железо и содержит гостевую ОС.",
        ),
        (
            "Для чего нужен Dockerfile?",
            "Для автоматической сборки образа: базовый образ, зависимости, копирование кода, команда запуска.",
        ),
        (
            "Зачем docker compose?",
            "Для одновременного описания и запуска нескольких связанных контейнеров, сетей и томов.",
        ),
    ]
    for q, a in qa:
        doc.add_paragraph(q, style="List Bullet")
        doc.add_paragraph(a)

    doc.save(out_file)
    print(f"Saved: {out_file}")


if __name__ == "__main__":
    main()
