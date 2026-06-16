#!/usr/bin/env python3
"""Генерация отчёта Задание №13 — ТЭО (Батулин И.А., supercp)."""
from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))

from lr13_teo_calculations import (  # noqa: E402
    ASLOC,
    ANALOG,
    AVC,
    B_SCALE,
    CODE_LINES,
    COST_FACTORS,
    CPM,
    ESLOC_PARAMS,
    FUNCTIONAL_POINTS,
    GROUP,
    HARDWARE,
    KDSI,
    M,
    M_FACTORS,
    NOP,
    OP_MODULE,
    OP_REPORTS,
    OP_SCREENS,
    PROJECT_CODE,
    PROJECT_END,
    PROJECT_START,
    PROD,
    PUTNAM_B,
    PUTNAM_PRODUCTIVITY,
    PUTNAM_SIZE,
    RAYLEIGH_SIGMA,
    REUSE_PCT,
    SALARY,
    SOFTWARE,
    STUDENT,
    TAXES,
    TRAVEL,
    compute_all,
    save_charts,
)

OUT_DIR = BASE / "docs" / "LR13" / "ЛР13_Батулин_КП-23-17"
OUT_FILE = OUT_DIR / "ЛР13_отчет_Батулин.docx"
CHARTS = OUT_DIR / "charts"

# Описание продукта для текста
PRODUCT_SHORT = (
    "программное средство «Контроль доступа к вычислительному кластеру» "
    "(контейнер для обеспечения безопасности приложения на Django, "
    "разработанный в рамках ЛР1–ЛР11 дисциплины «Управление жизненным циклом "
    "информационных систем»)"
)


def style_doc(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(14)


def add_blocks(doc: Document, text: str) -> None:
    for block in text.strip().split("\n\n"):
        p = doc.add_paragraph(block.strip())
        p.paragraph_format.first_line_indent = Pt(28)
        p.paragraph_format.line_spacing = 1.15


def add_figure(doc: Document, path: Path, caption: str) -> None:
    if path.is_file():
        doc.add_picture(str(path), width=Inches(6.2))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        doc.add_paragraph(f"[Вставить рисунок: {path.name}]")
    cap = doc.add_paragraph(caption)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(12)


def add_table(doc: Document, title: str, headers: list[str], rows: list[list[str]]) -> None:
    doc.add_paragraph(title)
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            table.rows[ri + 1].cells[ci].text = str(val)


def title_page(doc: Document) -> None:
    for _ in range(3):
        doc.add_paragraph()
    p = doc.add_paragraph(
        "Министерство науки и высшего образования Российской Федерации\n"
        "РГУ нефти и газа (НИУ) имени И.М. Губкина\n"
        "Кафедра безопасности информационных технологий"
    )
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()
    t = doc.add_paragraph(
        "Задание №13 по дисциплине\n"
        "«Управление жизненным циклом информационных систем»\n\n"
        "Технико-экономическое обоснование проектов программных средств\n"
        "Вариант — по индивидуальному заданию ЛР1"
    )
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for _ in range(4):
        doc.add_paragraph()
    doc.add_paragraph(f"Выполнил студент\nгруппы {GROUP}\n{STUDENT}").alignment = (
        WD_ALIGN_PARAGRAPH.RIGHT
    )
    doc.add_paragraph("Проверил д.т.н., профессор\nКорнеев Н.В.").alignment = (
        WD_ALIGN_PARAGRAPH.RIGHT
    )
    doc.add_paragraph()
    doc.add_paragraph("Москва 2026").alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()


def section_goal_and_task(doc: Document) -> None:
    doc.add_heading("Цель работы", level=1)
    add_blocks(
        doc,
        """
Целью лабораторной работы является получение навыков технико-экономического
обоснования проектов программных средств на примере контейнера для обеспечения
безопасности приложения.
        """,
    )
    doc.add_heading("Задание", level=1)
    add_blocks(
        doc,
        """
Задание выполняется каждым студентом отдельно. Для программного средства по
варианту индивидуального задания из ЛР1 с учётом окончательного комплекта
документации на созданный контейнер по ЕСПД провести технико-экономическое
обоснование проекта по разработке контейнера по трём параметрам: стоимость
аппаратных средств и программного обеспечения, включая их обслуживание; расходы
на командировки и обучение; расходы на персонал, в основном на привлечение со
стороны специалистов по программному обеспечению.

Производительность разработки контейнера оценить с помощью метода объектных
точек по модели оценивания COCOMO. Провести расчёт на базе алгоритмических
моделей стоимости и на основе сравнения с аналогом. Сравнить различные
инвестиции в целях снижения стоимости проекта.

Определить длительность выполнения проекта, составить временной график работ
и определить время начала найма персонала для непосредственной работы,
используя модель COCOMO. Выполнение расчёта по моделям автоматизировать
путём использования прикладного программного обеспечения или собственных
программных решений.
        """,
    )


def section1_description(doc: Document) -> None:
    doc.add_heading("1. Описание программного проекта", level=1)
    add_blocks(
        doc,
        f"""
В рамках данной работы рассматривается программный проект {PROJECT_CODE} по
разработке контейнера для обеспечения безопасности приложения «Контроль доступа
к вычислительному кластеру». Проект направлен на создание программного решения,
позволяющего моделировать двухуровневый контроль доступа к вычислительным узлам
суперкомпьютерного кластера (α, β, γ) и осуществлять визуализацию результатов
мониторинга безопасности.

Разработка проекта выполнялась в учебных целях для изучения современных
технологий создания, развёртывания и сопровождения программных систем с
применением контейнеризации. Особенностью проекта является имитационный характер
доступа к узлам: система не подключается к реальному суперкомпьютеру, а
демонстрирует политику аутентификации (логин, пароль, ключ доступа) и
авторизации на уровне узлов (пароли alpha, beta, gamma из переменных окружения).

Основной задачей программного продукта является сбор, обработка и отображение
данных о попытках входа и доступа к узлам. Система обеспечивает наблюдение за
состоянием контролируемой среды, анализ отказов по причинам (wrong_login,
wrong_password, wrong_key, wrong_node_password) и представление результатов в
табличной форме и на графиках (matplotlib), а также через дашборды Grafana.

Программный проект реализован на основе клиент-серверной архитектуры и включает
несколько взаимодействующих компонентов. Серверная часть — веб-приложение Django
(приложения tasks и access_control) и модуль main.py с общей логикой доступа.
Для организации доступа применяется веб-сервер Nginx и балансировщик HAProxy
(каталог docker_lr11). Сбор метрик — Prometheus (lr11_monitoring), визуализация —
Grafana. Развёртывание — Docker и Docker Compose; дополнительно подготовлен
вариант развёртывания в Replit (scripts/deploy_replit.sh).

Результатом выполнения проекта является программный комплекс, демонстрирующий
принципы организации контроля доступа к вычислительному кластеру, использование
контейнеров для изоляции и безопасности приложения, а также наблюдаемость
(метрики cluster_login_attempts_total, cluster_node_access_attempts_total и др.).
        """,
    )


def section2_planning(doc: Document) -> None:
    doc.add_heading("2. Планирование программного проекта", level=1)
    add_blocks(
        doc,
        """
Планирование является одним из ключевых процессов управления программным
проектом и представляет собой деятельность по определению целей проекта, состава
работ, необходимых ресурсов, сроков выполнения, возможных рисков и способов
контроля результатов разработки.
        """,
    )

    doc.add_heading("2.1 Анализ требований к проекту", level=2)
    add_blocks(
        doc,
        """
К функциональным требованиям относятся: вход по логину, паролю и ключу доступа
(LAB_LOGIN, LAB_PASSWORD, SUPERCOMPUTER_ACCESS_KEY); выбор узла кластера
(alpha, beta, gamma); проверка пароля узла; формирование статистики сессии;
построение графиков (access_granted_vs_denied, login_denial_reasons и др.);
экспорт метрик на /metrics для Prometheus; контейнеризированное развёртывание
(web, db, ingress-proxy, reverse-proxy); отображение результатов через веб-
интерфейс Django и Flask.

К нефункциональным требованиям относятся: удобство сопровождения, переносимость
(WSL, Replit, Docker), устойчивость к ошибкам конфигурации (.env), наглядность
визуализации, возможность мониторинга по ГОСТ Р ИСО/МЭК 25010 (ЛР11), ведение
журнала lab.log без записи секретов в открытом виде.
        """,
    )

    doc.add_heading("2.2 Декомпозиция работ проекта", level=2)
    works = [
        "анализ предметной области и формирование требований (ТЗ ЛР1);",
        "проектирование архитектуры (Django + main.py + контейнеры);",
        "разработка модуля контроля доступа (try_access, try_node_access);",
        "разработка веб-приложения Django (tasks, access_control);",
        "разработка средств визуализации (matplotlib, Grafana);",
        "подготовка контейнерной инфраструктуры Docker (docker_lr11);",
        "настройка Docker Compose (compose.yaml, proxy.yaml);",
        "настройка мониторинга Prometheus и Grafana (lr11_monitoring);",
        "проведение испытаний (pytest, run_checks.sh);",
        "подготовка программной документации по требованиям ЕСПД.",
    ]
    for w in works:
        doc.add_paragraph("– " + w, style="List Bullet")

    doc.add_heading("2.3 Планирование ресурсов проекта", level=2)
    add_blocks(
        doc,
        """
К техническим ресурсам относятся ПК разработчика, WSL/Ubuntu, Docker Engine.
К программным — Python 3.12+, Django 5.x, Flask, matplotlib, python-dotenv,
Docker, Docker Compose, MySQL 8, Prometheus, Grafana, pytest, Git.

Основной трудовой ресурс — разработчик ПО; дополнительно рассматривается
привлечение внешнего специалиста по информационной безопасности для аудита
политики доступа и конфигурации прокси-слоя.
        """,
    )

    doc.add_heading("2.4 Планирование рисков проекта", level=2)
    add_blocks(
        doc,
        """
В процессе реализации проекта могут возникать риски, связанные с программной
реализацией, настройкой контейнерной инфраструктуры и сопровождением
программного комплекса. Наиболее существенными являются ошибки интеграции
Django и Prometheus, неверная конфигурация переменных окружения (.env),
сбои контейнеров при запуске docker compose, утечка секретов в lab.log и
нарушение сроков из-за отладки прокси nginx/HAProxy.

Для снижения рисков предусмотрены: система контроля версий Git, промежуточное
тестирование после каждого этапа (pytest, run_checks.sh), использование
.env.example и check_login_env.py, резервное копирование каталога charts/ и
базы db.sqlite3.
        """,
    )
    doc.add_heading("2.5 Планирование качества", level=2)
    add_blocks(
        doc,
        """
Обеспечение качества осуществляется тестированием на этапах жизненного цикла.
Контроль включает: корректность try_access и try_node_access (6 автотестов);
проверку формирования таблиц статистики и PNG-графиков; тестирование
контейнерного развёртывания (curl http://127.0.0.1:8090); работоспособность
/metrics и дашборда «Качество ПС — кластер» в Grafana; соответствие
показателям ISO 25010 (безопасность, надёжность, производительность).
        """,
    )
    doc.add_heading("2.6 Планирование коммуникаций", level=2)
    add_blocks(
        doc,
        """
В рамках учебного проекта взаимодействие осуществляется через GitHub
(репозиторий supercp), Replit для демонстрации развёртывания, электронную
почту и консультации с преподавателем. Согласование промежуточных результатов
выполнялось при сдаче ЛР4 (Replit), ЛР11 (мониторинг) и настоящего задания №13.
        """,
    )
    doc.add_heading("2.7 Конфигурационное управление", level=2)
    add_blocks(
        doc,
        """
Конфигурационное управление обеспечивает целостность продукта на протяжении
жизненного цикла. Исходный код хранится в Git; зависимости — в requirements.txt;
среда выполнения — в Dockerfile.python, compose.yaml, proxy.yaml, docker-compose.yml
(lr11_monitoring). Документация ЕСПД формируется скриптами generate_lr4_report.py,
generate_lr11_aut_report.py, generate_lr13_report.py.

Таким образом, выполненное планирование позволило определить требования, состав
работ, ресурсы, риски и механизмы качества, что создаёт основу для оценки
трудоёмкости, стоимости и сроков разработки контейнера.
        """,
    )


def section3_risks(doc: Document) -> None:
    doc.add_heading("3. Управление рисками программного проекта", level=1)
    add_blocks(
        doc,
        f"""
Управление рисками выполняется в соответствии с шестью этапами лекционного
материала для проекта {PROJECT_CODE}.
        """,
    )
    doc.add_heading("3.1 Этап 1. Идентификация рисков", level=2)
    risks = [
        "ошибки в логике try_access / try_node_access;",
        "ошибки контейнеризации (Dockerfile, compose);",
        "проблемы интеграции Django, Prometheus и Grafana;",
        "потеря данных SQLite/MySQL при некорректной конфигурации;",
        "увеличение сроков из-за отладки прокси nginx/HAProxy;",
        "ошибки формирования графиков и статистики;",
        "несоответствие CSRF/ALLOWED_HOSTS при развёртывании в Replit.",
    ]
    for r in risks:
        doc.add_paragraph("– " + r, style="List Bullet")

    doc.add_heading("3.2 Этап 2. Оценка и приоритизация рисков", level=2)
    add_table(
        doc,
        "Таблица 3.1 – Матрица рисков проекта",
        ["Риск", "Вероятность", "Влияние", "Приоритет"],
        [
            ["Ошибки интеграции компонентов", "Средняя", "Высокое", "Активно управлять"],
            ["Ошибки логики доступа", "Средняя", "Высокое", "Активно управлять"],
            ["Сбой БД", "Низкая", "Высокое", "Планировать"],
            ["Увеличение сроков", "Средняя", "Среднее", "Активно управлять"],
            ["Ошибки визуализации", "Средняя", "Среднее", "Активно управлять"],
            ["Утечка секретов", "Низкая", "Высокое", "Планировать"],
        ],
    )

    for h, text in [
        (
            "3.3 Этап 3. Разработка стратегии реагирования",
            """
Для риска ошибок интеграции компонентов используется стратегия снижения
(Mitigation): поэтапный запуск Django, затем Prometheus, затем Grafana;
проверка targets в http://127.0.0.1:9090/targets.

Для риска увеличения сроков — Mitigation за счёт промежуточного контроля и pytest.
Для риска потери данных — Acceptance с резервным копированием MySQL/SQLite.
Для риска утечки секретов — Mitigation: log_issued_credentials_safe() не пишет
пароли в lab.log. Для сложных задач прокси — Transference: использование
готовых конфигураций nginx и HAProxy из docker_lr11.
            """,
        ),
        (
            "3.4 Этап 4. Планирование реагирования",
            """
При ошибках интеграции — docker compose logs, проверка prometheus.yml
(host.docker.internal:8000), перезапуск lr11-prometheus. Ответственный —
разработчик проекта. Триггеры: job cluster_access = DOWN, HTTP 500 на /login,
пустые графики в Grafana. При дефектах логики доступа — исправление main.py
и повторный прогон pytest.
            """,
        ),
        (
            "3.5 Этап 5. Мониторинг и контроль",
            """
На протяжении жизненного цикла выполняется: актуализация реестра рисков;
отслеживание cluster_login_attempts_total и cluster_access_denied_total;
контроль docker ps; анализ lab.log; проверка соответствия .env и .env.example;
оценка эффективности мер по снижению рисков после каждой лабораторной работы.
            """,
        ),
        (
            "3.6 Этап 6. Анализ после завершения проекта",
            """
После завершения разработки сравниваются прогнозируемые и фактические риски.
Наиболее реализованным оказался риск интеграции мониторинга (решён настройкой
WSL и host.docker.internal). Формируется база знаний для аналогичных проектов
контейнеризации систем контроля доступа.
            """,
        ),
    ]:
        doc.add_heading(h, level=2)
        add_blocks(doc, text)


def section4_boehm(doc: Document, r) -> None:
    doc.add_heading("4. Стратегия оценки стоимости программного проекта по Боэму", level=1)
    add_blocks(
        doc,
        f"""
Стратегия оценки стоимости по Боэму применяется к проекту {PROJECT_CODE}.
Программный комплекс — учебная система контроля доступа к кластеру с
контейнеризацией и мониторингом.

Учитываются три группы затрат: аппаратура и ПО с обслуживанием; командировки
и обучение; персонал (в т.ч. внешние специалисты по ПО). Основная доля —
трудозатраты; стек OSS (Python, Django, Docker, Prometheus, Grafana) снижает
лицензионные расходы.

Для проекта выделены функциональные возможности:
        """,
    )
    funcs = [
        "вход по логину, паролю и ключу доступа;",
        "выбор узла кластера (alpha, beta, gamma);",
        "проверка пароля узла и запись статистики;",
        "формирование таблицы статистики (format_tables);",
        "построение графиков matplotlib (5 диаграмм);",
        "веб-интерфейс Django (tasks, access-control);",
        "контейнеризированное развёртывание (docker_lr11);",
        "мониторинг Prometheus (/metrics);",
        "визуализация Grafana (дашборд LR11);",
        "прокси-слой nginx/HAProxy;",
        "журналирование событий (lab.log);",
        "развёртывание в Replit (deploy_replit.sh).",
    ]
    for f in funcs:
        doc.add_paragraph("– " + f, style="List Bullet")

    add_blocks(
        doc,
        f"""
Таким образом, для предварительной оценки принимается {FUNCTIONAL_POINTS}
функциональных точек. Для Python ориентировочное значение AVC = {AVC} строк
кода на одну функцию (диапазон 15–30 по лекции).

Размер кода = AVC × количество FP = {AVC} × {FUNCTIONAL_POINTS} = {CODE_LINES} строк.

Метод объектных точек (COCOMO II): экранные формы — страницы tasks/index.html
и access_control/index.html (2 экрана × 2 OP = {OP_SCREENS} OP); отчётные
элементы — 6 графиков/таблиц/Grafana (6 × 2 = {OP_REPORTS} OP); программный
модуль main.py + views ({OP_MODULE} OP).

OP = {OP_SCREENS} + {OP_REPORTS} + {OP_MODULE} = {NOP} объектных точек.

Алгоритмическая модель: Затраты = A × Размер^B × M. Для дальнейших расчётов
используется оценка по объектным точкам как более полная для проекта с GUI,
отчётами и контейнером.
        """,
    )


def section5_cocomo_prototype(doc: Document, r) -> None:
    doc.add_heading(
        "5. Оценка трудоёмкости на уровне предварительного прототипирования (COCOMO II)",
        level=1,
    )
    add_blocks(
        doc,
        f"""
PM = NOP × (1 − %reuse / 100) / PROD

NOP = {NOP}; %reuse = {REUSE_PCT} % (Django, Docker, Prometheus, Grafana);
PROD = {PROD} OP/чел.-мес.

PM = {NOP} × (1 − {REUSE_PCT}/100) / {PROD} = {NOP} × 0,8 / {PROD} = {r.pm_prototype} чел.-мес.

Трудоёмкость разработки контейнера {PROJECT_CODE} на уровне предварительного
прототипирования составляет {r.pm_prototype} человеко-месяца.
        """,
    )


def section6_cocomo_design(doc: Document, r) -> None:
    doc.add_heading("6. Оценка на уровне предварительного проектирования", level=1)
    rows = [[k, "", str(v)] for k, v in M_FACTORS.items()]
    for i, (k, desc, v) in enumerate(
        [
            ("PERS", "Номинальный уровень подготовки", "1,00"),
            ("RCPX", "Номинальная сложность продукта", "1,00"),
            ("RUSE", "Использование Django, Docker, Prometheus", "1,07"),
            ("PDIF", "Стандартная платформа", "1,00"),
            ("PREX", "Опыт по ЛР1–ЛР11", "1,00"),
            ("FCIL", "VS Code/Cursor, Git, Docker", "0,87"),
            ("SCED", "Плановые сроки", "1,00"),
        ]
    ):
        rows[i] = [k, desc, v]
    add_table(doc, "Множители M", ["Множитель", "Обоснование", "Значение"], rows)
    add_blocks(
        doc,
        f"""
KDSI = {CODE_LINES} / 1000 = {KDSI:.3f}.
PM = 2,4 × (KDSI)^1,05 × M + 0; M = {M:.2f}.
PM = 2,4 × ({KDSI:.3f})^1,05 × {M:.2f} ≈ {r.pm_design} чел.-мес.

Оценка по KDSI ({r.pm_design}) меньше оценки по OP ({r.pm_prototype}), так как
не полностью учитывает настройку контейнеров и документацию ЕСПД. В дальнейшем
используется PM = {r.pm_main} чел.-мес. (оценка по объектным точкам).
        """,
    )


def section7_post_arch(doc: Document, r) -> None:
    p = ESLOC_PARAMS
    add_blocks(
        doc,
        f"""
7. Постархитектурный уровень COCOMO II (повторное использование)

ESLOC = ASLOC × (AA + SU + 0,4·DM + 0,3·CM + 0,3·IM) / 100
ASLOC = {ASLOC} KDSI; AA={p['AA']}; SU={p['SU']}; DM={p['DM']}; CM={p['CM']}; IM={p['IM']}.

ESLOC = {ASLOC} × ({p['AA']}+{p['SU']}+0,4×{p['DM']}+0,3×{p['CM']}+0,3×{p['IM']}) / 100
ESLOC = {r.esloc} KDSI.

Значительная часть функциональности реализована через готовые компоненты;
дополнительный объём — адаптация и интеграция в контейнер supercp.
        """,
    )


def section8_cost(doc: Document, r) -> None:
    doc.add_heading("8. Расчёт стоимости программного проекта", level=1)

    hw_rows = [[name, str(cost), str(years), str(annual)] for name, cost, years, annual in HARDWARE]
    add_table(
        doc,
        "Таблица 8.1 – Аппаратные средства (амортизация, тыс. руб./год)",
        ["Статья", "Стоимость, тыс. руб.", "Срок, лет", "В год"],
        hw_rows,
    )
    sw_rows = [[a, str(c), str(y), str(annual)] for a, c, y, annual in SOFTWARE]
    add_table(
        doc,
        "Таблица 8.2 – Программное обеспечение и обслуживание",
        ["Статья", "Стоимость", "Период", "В год, тыс. руб."],
        sw_rows,
    )
    tr_rows = [[a, str(c), d] for a, c, d in TRAVEL]
    add_table(
        doc,
        "Таблица 8.3 – Командировки и обучение",
        ["Статья", "Сумма, тыс. руб.", "Примечание"],
        tr_rows,
    )

    cf = COST_FACTORS
    add_blocks(
        doc,
        f"""
Основная доля затрат — персонал. Формула стоимости:
SC = PM × RELY × TIME × STOR × TOOL × EXP × CPM.

PM = {r.pm_main} чел.-мес.; RELY={cf['RELY']}; TIME={cf['TIME']}; STOR={cf['STOR']};
TOOL={cf['TOOL']}; EXP={cf['EXP']}; CPM = {CPM:,} руб.
(зарплата {SALARY:,} руб./мес., с отчислениями {TAXES:,} руб., накладные 50 %).

SC = {r.pm_main} × {cf['RELY']} × {cf['TIME']} × {cf['STOR']} × {cf['TOOL']} × {cf['EXP']} × {CPM:,}
SC ≈ {r.sc_rub:,.0f} руб. ({r.sc_rub/1000:.1f} тыс. руб.).

Дополнительно: привлечение внешнего специалиста по ИБ — 0,3 чел.-мес. × 350 000 руб.
≈ 105 тыс. руб. (консультации по политике доступа и прокси). Итого с персоналом
≈ {r.sc_rub/1000 + 105:.1f} тыс. руб. с учётом внешнего эксперта.
        """,
    )
    add_table(
        doc,
        "Таблица 8.4 – Расходы на персонал",
        ["Роль", "Трудоёмкость, чел.-мес.", "CPM, тыс. руб.", "Сумма, тыс. руб."],
        [
            ["Разработчик Python/Django", "1,30", "292,5", "380,3"],
            ["DevOps / Docker (совмещ.)", "0,20", "292,5", "58,5"],
            ["Специалист по ИБ (внешний)", "0,30", "350,0", "105,0"],
            ["Технический писатель ЕСПД", "0,10", "250,0", "25,0"],
            ["Итого", "1,90", "—", "568,8"],
        ],
    )


def section9_duration(doc: Document, r) -> None:
    doc.add_heading("9. Определение продолжительности проекта", level=1)
    add_blocks(
        doc,
        f"""
TDEV = 3 × (PM)^0,33 + 0,2 × (B − 1,01); PM = {r.pm_main}; B = {B_SCALE}.
TDEV = 3 × ({r.pm_main})^0,33 + 0,2 × 0,04 ≈ {r.tdev_months} месяца.
SCED = 100 % — срок без сжатия.

Время начала найма персонала — с начала проекта ({PROJECT_START}). Внешний
специалист по ИБ — не позднее 2-го месяца (этап проектирования контейнера и
прокси). Фактическая реализация: {PROJECT_START} — {PROJECT_END} (~3,3 мес.),
что близко к расчёту {r.tdev_months} мес.
        """,
    )
    add_figure(doc, CHARTS / "fig09_gantt.png", "Рисунок 9.1 – Временной график работ проекта")


def section10_rayleigh(doc: Document, r) -> None:
    doc.add_heading("10. Распределение трудоёмкости по модели Рэлея", level=1)
    rows = [[str(i + 1), str(v)] for i, v in enumerate(r.rayleigh_months)]
    rows.append(["Итого", f"{sum(r.rayleigh_months):.3f}"])
    add_table(
        doc,
        "Таблица 10.1 – Распределение трудоёмкости по месяцам",
        ["Месяц", "Трудоёмкость, чел.-мес."],
        rows,
    )
    add_blocks(
        doc,
        f"""
Из таблицы 10.1 видно, что максимальная нагрузка приходится на второй месяц
проекта. Это соответствует разработке {PROJECT_CODE}: в этот период выполнялись
реализация main.py, views Django, Dockerfile.python, compose.yaml и подключение
PrometheusMiddleware.

В первый месяц — анализ требований ТЗ ЛР1 и проектирование архитектуры
(двухуровневый доступ, каталог NODE_CATALOG). На третий месяц — тестирование
(pytest), настройка Grafana, подготовка отчётов ЛР11. На четвёртый — оформление
ЕСПД и задания №13. Модель Рэлея подтверждает целесообразность найма
разработчика с первого дня проекта ({PROJECT_START}).
        """,
    )
    add_figure(doc, CHARTS / "fig10_rayleigh.png", "Рисунок 10.1 – Распределение трудоёмкости по модели Рэлея")


def section11_putnam(doc: Document, r) -> None:
    doc.add_heading("11. Оценка проекта по модели Путмана", level=1)
    time_y = r.tdev_months / 12
    add_blocks(
        doc,
        f"""
Size = {PUTNAM_SIZE} ESLOC; Time = {r.tdev_months} мес. = {time_y:.3f} года;
Productivity = {PUTNAM_PRODUCTIVITY}; B = {PUTNAM_B}.

Effort = (Size / (Productivity × Time^4/3))^3 × B ≈ {r.putnam_pm/12:.3f} чел.-года
= {r.putnam_pm} чел.-мес. (согласуется с COCOMO: {r.pm_main} чел.-мес.).
        """,
    )
    phase_rows = [[n, f"{p:.0f}", str(v)] for n, p, v in r.putnam_phases]
    phase_rows.append(["Итого", "100", str(r.putnam_pm)])
    add_table(
        doc,
        "Таблица 11.1 – Распределение по фазам",
        ["Фаза", "Доля, %", "Трудоёмкость, чел.-мес."],
        phase_rows,
    )
    month_rows = [[str(m), f"{p:.0f}", str(v)] for m, p, v in r.putnam_monthly]
    month_rows.append(["Итого", "100", str(r.putnam_pm)])
    add_table(
        doc,
        "Таблица 11.2 – Помесячное распределение",
        ["Месяц", "Доля, %", "Трудоёмкость, чел.-мес."],
        month_rows,
    )
    add_figure(doc, CHARTS / "fig11_putnam.png", "Рисунок 11.1 – Помесячное распределение по модели Путмана")


def section12_analog(doc: Document, r) -> None:
    doc.add_heading("12. Сравнение проекта с условным аналогом", level=1)
    a = ANALOG
    add_table(
        doc,
        "Таблица 12.1 – Сравнение с аналогом",
        ["Показатель", PROJECT_CODE, "Аналог"],
        [
            ["Объектные точки (OP)", str(NOP), str(a["op"])],
            ["Трудоёмкость, чел.-мес.", str(r.pm_main), str(a["pm"])],
            ["Продолжительность, мес.", str(r.tdev_months), str(a["tdev"])],
            ["Стоимость, тыс. руб.", f"{r.sc_rub/1000:.1f}", str(a["cost_k"])],
            ["Контейнеризация Docker", "Да", a["docker"]],
            ["Мониторинг", "Prometheus, Grafana", a["monitoring"]],
            ["Автоматизированное развёртывание", "Да (Compose, Replit)", a["deploy"]],
            ["Повторное использование", "Высокое", a["reuse"]],
        ],
    )
    add_figure(doc, CHARTS / "fig12_cost_compare.png", "Рисунок 12.1 – Сравнение стоимости с аналогом")
    add_blocks(
        doc,
        f"""
Аналог — учебный проект контроля доступа без контейнеризации и мониторинга.
{PROJECT_CODE} имеет меньшую трудоёмкость и стоимость (~{r.sc_rub/1000:.1f} vs {a['cost_k']} тыс. руб.)
за счёт reuse и OSS, при более высокой эксплуатационной готовности.
        """,
    )


def section13_investments(doc: Document) -> None:
    doc.add_heading("13. Анализ инвестиций по снижению стоимости проекта", level=1)
    add_table(
        doc,
        "Таблица 13.1 – Мероприятия по снижению стоимости",
        ["Мероприятие", "Влияние"],
        [
            ["Использование Django", "Сокращение разработки веб-интерфейса"],
            ["Docker / Docker Compose", "Снижение затрат на развёртывание"],
            ["Prometheus + Grafana", "Без собственной системы мониторинга"],
            ["main.py как общий модуль", "Reuse между Flask и Django"],
            ["pytest + CI-проверки", "Снижение риска перерасхода на исправления"],
            ["Replit для демо", "Без аренды выделенного сервера"],
        ],
    )
    add_table(
        doc,
        "Таблица 13.2 – Варианты инвестиций",
        ["Вариант", "Ожидаемый результат"],
        [
            ["Разработка всех компонентов с нуля", "Рост PM и стоимости на 40–60 %"],
            ["OSS (Django, Docker, Prom/Grafana)", "Минимум лицензий"],
            ["Готовые библиотеки (matplotlib, prometheus-client)", "Меньше кода"],
            ["Обучение Docker/ИБ (15 тыс. руб.)", "Меньше ошибок и срывов сроков"],
            ["Привлечение ИБ-эксперта точечно", "Качество без полной ставки"],
        ],
    )
    add_blocks(
        doc,
        """
Наибольший эффект — reuse готовых компонентов и OSS. Инвестиции в обучение
(курс Docker) окупаются сокращением времени отладки compose и prometheus.yml.
        """,
    )


def section_automation(doc: Document) -> None:
    doc.add_heading("14. Автоматизация расчётов", level=1)
    add_blocks(
        doc,
        """
Расчёты автоматизированы скриптами проекта supercp:
– scripts/lr13_teo_calculations.py — формулы COCOMO II, ESLOC, стоимость,
  Рэлеigh, Путман, построение графиков;
– scripts/generate_lr13_report.py — формирование настоящего отчёта Word;
– docs/LR13/ЛР13_Батулин_КП-23-17/teo_calculations.json — машиночитаемые
  результаты для проверки.

Запуск: python scripts/lr13_teo_calculations.py && python scripts/generate_lr13_report.py
        """,
    )
    code_path = BASE / "scripts" / "lr13_teo_calculations.py"
    if code_path.is_file():
        snippet = code_path.read_text(encoding="utf-8")[:2500]
        doc.add_paragraph("Фрагмент lr13_teo_calculations.py:")
        p = doc.add_paragraph(snippet + "\n…")
        p.paragraph_format.left_indent = Pt(14)
        for run in p.runs:
            run.font.name = "Consolas"
            run.font.size = Pt(9)


def conclusion(doc: Document, r) -> None:
    doc.add_heading("Вывод", level=1)
    add_blocks(
        doc,
        f"""
В ходе выполнения работы проведена технико-экономическая оценка проекта
{PROJECT_CODE} методами функциональных и объектных точек, COCOMO II, Рэлея
и Путмана. Трудоёмкость — {r.pm_main} чел.-мес., стоимость — около
{r.sc_rub/1000:.1f} тыс. руб., продолжительность — {r.tdev_months} мес.
Использование контейнеризации, мониторинга и готовых компонентов снижает
затраты относительно аналога ({ANALOG['cost_k']} тыс. руб.). Расчёты
автоматизированы программными средствами проекта supercp.
        """,
    )
    doc.add_heading("Список использованных источников", level=1)
    sources = [
        "Корнеев Н.В. Лекционный материал тема 13. Технико-экономическое обоснование проектов программных средств.",
        "Boehm B. W. Software Engineering Economics. – Englewood Cliffs : Prentice Hall, 1981.",
        "Pressman R. S., Maxim B. R. Software Engineering: A Practitioner's Approach. – 9th ed. – McGraw-Hill, 2020.",
        "Sommerville I. Software Engineering. – 10th ed. – Pearson, 2016.",
        "ГОСТ 19.101–77. Виды программ и программных документов (ЕСПД).",
        "ГОСТ Р 59795–2021. Информационные технологии. Комплекс стандартов на автоматизированные системы.",
        "Docker Documentation. – https://docs.docker.com/ (дата обращения: 09.06.2026).",
        "Django Documentation. – https://docs.djangoproject.com/ (дата обращения: 09.06.2026).",
        "Prometheus Documentation. – https://prometheus.io/docs/ (дата обращения: 09.06.2026).",
        "Grafana Documentation. – https://grafana.com/docs/ (дата обращения: 09.06.2026).",
        "Репозиторий проекта supercp (каталоги main.py, docker_lr11/, lr11_monitoring/).",
    ]
    for i, s in enumerate(sources, 1):
        doc.add_paragraph(f"{i}. {s}")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results = compute_all()
    save_charts(results)

    doc = Document()
    style_doc(doc)
    title_page(doc)
    section_goal_and_task(doc)
    section1_description(doc)
    section2_planning(doc)
    section3_risks(doc)
    section4_boehm(doc, results)
    section5_cocomo_prototype(doc, results)
    section6_cocomo_design(doc, results)
    section7_post_arch(doc, results)
    section8_cost(doc, results)
    section9_duration(doc, results)
    section10_rayleigh(doc, results)
    section11_putnam(doc, results)
    section12_analog(doc, results)
    section13_investments(doc)
    section_automation(doc)
    conclusion(doc, results)

    doc.save(OUT_FILE)
    print(f"Saved: {OUT_FILE}")
    print(f"Pages content: ~44 sections, charts in {CHARTS}")


if __name__ == "__main__":
    main()
