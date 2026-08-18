from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from datetime import date, datetime, timedelta

from app.db.models import Language, BookingStatus, Service, ServiceCategory


def language_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"),
                InlineKeyboardButton(text="🇺🇦 Українська", callback_data="lang_ua"),
            ]
        ]
    )


def categories_kb(categories: list[ServiceCategory], lang: Language) -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(
                text=c.name_ru if lang == Language.RU else c.name_ua,
                callback_data=f"cat_{c.id}",
            )
        ]
        for c in categories
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def services_kb(services: list[Service], lang: Language) -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(
                text=(
                    f"{s.name_ru if lang == Language.RU else s.name_ua}"
                    f" — от {s.price_from} грн"
                ),
                callback_data=f"svc_{s.id}",
            )
        ]
        for s in services
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def calendar_kb(from_date: date, lang: Language) -> InlineKeyboardMarkup:
    days: list[list[InlineKeyboardButton]] = []
    week: list[InlineKeyboardButton] = []
    month_names = {
        Language.RU: {
            1: "Янв", 2: "Фев", 3: "Мар", 4: "Апр", 5: "Май", 6: "Июн",
            7: "Июл", 8: "Авг", 9: "Сен", 10: "Окт", 11: "Ноя", 12: "Дек",
        },
        Language.UA: {
            1: "Січ", 2: "Лют", 3: "Бер", 4: "Кві", 5: "Тра", 6: "Чер",
            7: "Лип", 8: "Сер", 9: "Вер", 10: "Жов", 11: "Лис", 12: "Гру",
        },
    }

    for i in range(14):
        d = from_date + timedelta(days=i)
        label = f"{d.day} {month_names[lang][d.month]} ({_weekday_short(d, lang)})"
        week.append(InlineKeyboardButton(text=label, callback_data=f"date_{d.isoformat()}"))
        if len(week) == 2:
            days.append(week)
            week = []
    if week:
        days.append(week)

    return InlineKeyboardMarkup(inline_keyboard=days)


def _weekday_short(d: date, lang: Language) -> str:
    ru = {0: "Пн", 1: "Вт", 2: "Ср", 3: "Чт", 4: "Пт", 5: "Сб", 6: "Нд"}
    ua = {0: "Пн", 1: "Вт", 2: "Ср", 3: "Чт", 4: "Пт", 5: "Сб", 6: "Нд"}
    return (ru if lang == Language.RU else ua)[d.weekday()]


def time_slots_kb(slots: list[str]) -> InlineKeyboardMarkup:
    buttons = []
    row: list[InlineKeyboardButton] = []
    for s in slots:
        row.append(InlineKeyboardButton(text=s, callback_data=f"time_{s}"))
        if len(row) == 4:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def confirm_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Подтвердить / Підтвердити", callback_data="book_confirm")],
            [InlineKeyboardButton(text="❌ Отменить / Скасувати", callback_data="book_cancel")],
        ]
    )


def booking_actions_kb(booking_id: int, can_cancel: bool, can_review: bool, lang: Language) -> InlineKeyboardMarkup:
    buttons: list[list[InlineKeyboardButton]] = []

    row: list[InlineKeyboardButton] = []
    if can_cancel:
        row.append(InlineKeyboardButton(
            text="❌ " + ("Отменить" if lang == Language.RU else "Скасувати"),
            callback_data=f"bact_cancel_{booking_id}",
        ))
    if can_review:
        row.append(InlineKeyboardButton(
            text="⭐ " + ("Оставить отзыв" if lang == Language.RU else "Залишити відгук"),
            callback_data=f"bact_review_{booking_id}",
        ))
    if row:
        buttons.append(row)

    buttons.append([
        InlineKeyboardButton(
            text="🔁 " + ("Повторить запись" if lang == Language.RU else "Повторити запис"),
            callback_data=f"bact_repeat_{booking_id}",
        )
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def status_kb(booking_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🕐 Принято", callback_data=f"status_{booking_id}_pending"),
                InlineKeyboardButton(text="🔧 В работе", callback_data=f"status_{booking_id}_in_work"),
            ],
            [
                InlineKeyboardButton(text="✅ Выполнено", callback_data=f"status_{booking_id}_done"),
                InlineKeyboardButton(text="🚫 Отменено", callback_data=f"status_{booking_id}_cancelled"),
            ],
        ]
    )


def rating_kb(booking_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="⭐", callback_data=f"rate_{booking_id}_5"),
                InlineKeyboardButton(text="⭐", callback_data=f"rate_{booking_id}_4"),
                InlineKeyboardButton(text="⭐", callback_data=f"rate_{booking_id}_3"),
                InlineKeyboardButton(text="⭐", callback_data=f"rate_{booking_id}_2"),
                InlineKeyboardButton(text="⭐", callback_data=f"rate_{booking_id}_1"),
            ]
        ]
    )


def back_kb(t: dict) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=t("back"), callback_data="back")]]
    )
