<div align="center">

# AutoLine Bot

### Telegram-бот автосервиса с записью на обслуживание

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![aiogram](https://img.shields.io/badge/aiogram-3.x-26C5DA?style=for-the-badge&logo=telegram&logoColor=white)](https://docs.aiogram.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Redis-7-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-00AA00?style=for-the-badge)](LICENSE)

<br/>

[![Website](https://img.shields.io/badge/🌐_Сайт-ms--dev--official-blue?style=for-the-badge&logo=netlify&logoColor=white)](https://ms-dev-official.netlify.app)
[![Telegram](https://img.shields.io/badge/✉️_Telegram-@ms__dev__codes-26C5DA?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/ms_dev_codes)

<br/>

[![Russian](https://img.shields.io/badge/🇷🇺_Русский-readme-blue?style=flat-square)](#russian)
[![Ukrainian](https://img.shields.io/badge/🇺🇦_Українська-readme-blue?style=flat-square)](#ukrainian)
[![English](https://img.shields.io/badge/🇬🇧_English-readme-blue?style=flat-square)](#english)

</div>

---

## Demo

### How it works

```mermaid
graph TB
    User([User]) -->|"/start"| Bot

    subgraph Bot ["AutoLine Bot"]
        direction TB
        FSM["FSM States<br/>category → service → date<br/>→ time → car → phone → confirm"]
        Admin["Admin Panel<br/>/today · /stats_week"]
        Review["Reviews<br/>auto-request after DONE"]
        Remind["Reminders<br/>24h + 2h before"]
    end

    Bot --> DB[(PostgreSQL)]
    Bot --> Redis[(Redis<br/>FSM state)]
    Bot --> APS[APScheduler]

    APS -.->|"24h / 2h"| User
    APS -.->|"2h after DONE"| User
```

### Booking flow

```mermaid
stateDiagram-v2
    [*] --> Category: /start
    Category --> Service: choose category
    Service --> Date: choose service
    Date --> Time: pick date (calendar)
    Time --> Car: pick time slot
    Car --> Phone: enter car info
    Phone --> Confirm: share contact / type phone
    Confirm --> [*]: confirm ✅
    Confirm --> [*]: cancel ❌
```

### Screenshots

| | |
|---|---|
| ![Start](assets/01_start.png) | ![Menu](assets/02_menu.png) |
| ![Category](assets/03_category.png) | ![Services](assets/04_usluglist.png) |
| ![Calendar](assets/05_calendar.png) | ![Time slots](assets/06_slots.png) |
| ![Phone](assets/07_phone.png) | ![Confirm](assets/08_confirm.png) |
| ![Contact manager](assets/09_contactmanager.png) | |

---

[English](#english) · [Українська](#ukrainian) · [Русский](#russian)

---

<a name="english"></a>

## English

A full-featured Telegram bot for a car service center — users can book appointments, view prices, leave reviews, and manage their bookings. Supports **Russian** and **Ukrainian** with instant language switching.

### Features

- **Bilingual (RU/UA)** — full i18n, switch language anytime
- **Step-by-step booking** — FSM scenario: category → service → date (inline calendar) → time slot → car info → phone → confirmation
- **My bookings** — upcoming & history, cancel, rebook in 1 tap
- **Service catalog** — categories with price ranges and durations
- **Reviews** — automatic request after service completion (1–5 stars + comment)
- **Reminders** — 24h and 2h before the appointment (APScheduler)
- **Admin panel** — today's bookings, status change, weekly stats
- **Anti-spam** — rate-limit middleware
- **Admin commands** — `/today` (bookings + status change), `/stats_week` (weekly stats). Access controlled via `ADMIN_IDS` in `.env`

### Tech Stack

<details>
<summary>View full stack</summary>

| Layer | Technology |
|---|---|
| Bot framework | aiogram 3.x |
| Database | PostgreSQL + SQLAlchemy 2.0 (async) |
| Migrations | Alembic |
| FSM storage | Redis |
| Scheduler | APScheduler |
| i18n | JSON dictionaries (RU/UA) |
| Deployment | Docker + docker-compose |

</details>

### Project Structure

<details>
<summary>View structure</summary>

```
autoline-telegram-bot/
├── app/
│   ├── bot.py              # Bot + Dispatcher + RedisStorage
│   ├── config.py           # Configuration from .env
│   ├── main.py             # Entry point
│   ├── db/                 # Models, engine, base
│   ├── handlers/           # FSM, admin, reviews, prices, common
│   ├── keyboards/          # Reply + Inline keyboards
│   ├── middlewares/        # i18n injection, rate-limit
│   ├── scheduler/          # Reminders & review requests
│   └── i18n/               # RU/UA JSON dictionaries
├── alembic/                # DB migrations
├── seed.py                 # Demo data seeder
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

</details>

---

<a name="ukrainian"></a>

## Українська

Повнофункціональний Telegram-бот для автосервісу — клієнти можуть записуватися на обслуговування, переглядати ціни, залишати відгуки та керувати своїми записами. Підтримує **російську** та **українську** мови з миттєвим перемиканням.

### Можливості

- **Двомовність (RU/UA)** — повна локалізація, зміна мови будь-якої міни
- **Запис крок за кроком** — FSM-сценарій: категорія → послуга → дата (інлайн-каленар) → час → авто → телефон → підтвердження
- **Мої записи** — майбутні та історія, скасування, повторний запис в 1 тап
- **Каталог послуг** — категорії з цінами та тривалістю
- **Відгуки** — автоматичний запит після виконання (1–5 зірок + коментар)
- **Нагадування** — за 24 год та 2 год до запису (APScheduler)
- **Адмін-панель** — записи на сьогодні, зміна статусу, статистика за тиждень
- **Захист від спаму** — rate-limit middleware
- **Адмін-команди** — `/today` (записи + зміна статусу), `/stats_week` (статистика за тиждень). Доступ через `ADMIN_IDS` у `.env`

### Технічний стек

<details>
<summary>Повний стек</summary>

| Шар | Технологія |
|---|---|
| Фреймворк бота | aiogram 3.x |
| База даних | PostgreSQL + SQLAlchemy 2.0 (async) |
| Міграції | Alembic |
| FSM-сховище | Redis |
| Планувальник | APScheduler |
| Локалізація | JSON-словники (RU/UA) |
| Деплой | Docker + docker-compose |

</details>

---

<a name="russian"></a>

## Русский

Полнофункциональный Telegram-бот для автосервиса — клиенты могут записываться на обслуживание, смотреть цены, оставлять отзывы и управлять своими записями. Поддерживает **русский** и **украинский** языки с мгновенным переключением.

### Возможности

- **Двуязычность (RU/UA)** — полная локализация, смена языка в любой момент
- **Запись пошагово** — FSM-сценарий: категория → услуга → дата (инлайн-календарь) → время → авто → телефон → подтверждение
- **Мои записи** — предстоящие и история, отмена, повторная запись в 1 тап
- **Каталог услуг** — категории с ценами и длительностью
- **Отзывы** — автоматический запрос после выполнения (1–5 звёзд + комментарий)
- **Напоминания** — за 24ч и 2ч до записи (APScheduler)
- **Админ-панель** — записи на сегодня, смена статуса, статистика за неделю
- **Защита от спама** — rate-limit middleware
- **Админ-команды** — `/today` (записи + смена статуса), `/stats_week` (статистика за неделю). Доступ через `ADMIN_IDS` в `.env`

### Технический стек

<details>
<summary>Полный стек</summary>

| Уровень | Технология |
|---|---|
| Фреймворк бота | aiogram 3.x |
| База данных | PostgreSQL + SQLAlchemy 2.0 (async) |
| Миграции | Alembic |
| FSM-хранилище | Redis |
| Планировщик | APScheduler |
| Локализация | JSON-словари (RU/UA) |
| Деплой | Docker + docker-compose |

</details>

---

## License

MIT
