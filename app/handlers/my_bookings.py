from aiogram import F, Router
from aiogram.types import CallbackQuery
from sqlalchemy import select

from app.db.engine import SessionMaker
from app.db.models import Booking, BookingStatus
from app.keyboards.inline import InlineKeyboardButton, InlineKeyboardMarkup

router = Router()

STATUS_LABELS = {
    "ru": {
        BookingStatus.PENDING: "🕐 Принята",
        BookingStatus.IN_WORK: "🔧 В работе",
        BookingStatus.DONE: "✅ Выполнена",
        BookingStatus.CANCELLED: "🚫 Отменена",
    },
    "ua": {
        BookingStatus.PENDING: "🕐 Прийнято",
        BookingStatus.IN_WORK: "🔧 В роботі",
        BookingStatus.DONE: "✅ Виконано",
        BookingStatus.CANCELLED: "🚫 Скасовано",
    },
}


def _at_label(lang: str) -> str:
    return "в" if lang == "ru" else "о"


async def build_bookings_view(db_user) -> tuple[str | None, InlineKeyboardMarkup | None]:
    """Список записей пользователя: (текст, клавиатура). (None, None) — записей нет."""
    async with SessionMaker() as session:
        bookings = (
            await session.execute(
                select(Booking)
                .where(Booking.user_id == db_user.id)
                .order_by(Booking.scheduled_at.desc())
            )
        ).scalars().all()

    if not bookings:
        return None, None

    lang = db_user.language.value
    lines: list[str] = []
    rows: list[list[InlineKeyboardButton]] = []

    for b in bookings:
        svc = b.service.name_ru if lang == "ru" else b.service.name_ua
        lines.append(
            f"{STATUS_LABELS[lang][b.status]}\n"
            f"🛠 {svc}\n🚗 {b.car_info}\n"
            f"📅 {b.scheduled_at:%d.%m.%Y} {_at_label(lang)} {b.scheduled_at:%H:%M}\n"
            f"№{b.id}"
        )

        row: list[InlineKeyboardButton] = []
        if b.status in (BookingStatus.PENDING, BookingStatus.IN_WORK):
            row.append(InlineKeyboardButton(
                text="❌ " + ("Отменить" if lang == "ru" else "Скасувати"),
                callback_data=f"bact_cancel_{b.id}",
            ))
        if b.status == BookingStatus.DONE and not b.review:
            row.append(InlineKeyboardButton(
                text="⭐ " + ("Отзыв" if lang == "ru" else "Відгук"),
                callback_data=f"bact_review_{b.id}",
            ))
        if row:
            rows.append(row)
        rows.append([
            InlineKeyboardButton(
                text="🔁 " + ("Повторить" if lang == "ru" else "Повторити"),
                callback_data=f"bact_repeat_{b.id}",
            )
        ])

    return "\n\n".join(lines), InlineKeyboardMarkup(inline_keyboard=rows)


@router.callback_query(F.data == "my_bookings")
async def show_bookings(callback: CallbackQuery, db_user, t) -> None:
    text, kb = await build_bookings_view(db_user)

    if text is None:
        await callback.message.edit_text(t("my_bookings_empty"))
        await callback.answer()
        return

    await callback.message.edit_text(f"{t('my_bookings_title')}\n\n{text}", reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("bact_cancel_"))
async def cancel_booking(callback: CallbackQuery, db_user, t) -> None:
    booking_id = int(callback.data.split("_")[-1])

    async with SessionMaker() as session:
        booking = await session.get(Booking, booking_id)
        if not booking or booking.user_id != db_user.id:
            await callback.answer(t("error"), show_alert=True)
            return
        if booking.status not in (BookingStatus.PENDING, BookingStatus.IN_WORK):
            await callback.answer(t("booking_cancel_too_late"), show_alert=True)
            return
        booking.status = BookingStatus.CANCELLED
        await session.commit()

    await callback.message.edit_text(t("booking_cancelled", id=booking_id))
    await callback.answer()


@router.callback_query(F.data.startswith("bact_review_"))
async def start_review(callback: CallbackQuery, db_user, t) -> None:
    from app.keyboards.inline import rating_kb

    booking_id = int(callback.data.split("_")[-1])

    async with SessionMaker() as session:
        booking = await session.get(Booking, booking_id)

    if not booking or booking.user_id != db_user.id:
        await callback.answer(t("error"), show_alert=True)
        return

    lang = db_user.language.value
    svc = booking.service.name_ru if lang == "ru" else booking.service.name_ua

    await callback.message.edit_text(
        t("review_ask", id=booking.id, service=svc),
        reply_markup=rating_kb(booking_id),
    )
    await callback.answer()
