from datetime import date, datetime, timedelta

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from sqlalchemy import func, select

from app.config import config
from app.db.engine import SessionMaker
from app.db.models import Admin, Booking, BookingStatus, Language, Review, Service

router = Router()


def _is_admin(telegram_id: int) -> bool:
    return telegram_id in config.admin_ids


@router.message(Command("today"))
async def cmd_today(message: Message, db_user, t) -> None:
    if not _is_admin(db_user.telegram_id):
        await message.answer(t("admin_only"))
        return

    today = date.today()
    async with SessionMaker() as session:
        result = await session.execute(
            select(Booking)
            .where(
                func.date(Booking.scheduled_at) == today,
                Booking.status != BookingStatus.CANCELLED,
            )
            .order_by(Booking.scheduled_at)
        )
        bookings = result.scalars().all()

    lang = db_user.language.value
    title = t("admin_today_title", date=today.strftime("%d.%m.%Y"))

    if not bookings:
        await message.answer(f"{title}\n\n{t('admin_today_empty')}")
        return

    lines = [title, ""]
    from app.keyboards.inline import InlineKeyboardMarkup, InlineKeyboardButton
    buttons = []
    for b in bookings:
        svc_name = b.service.name_ru if lang == "ru" else b.service.name_ua
        tm = b.scheduled_at.strftime("%H:%M")
        lines.append(f"  {tm} — {svc_name} — {b.car_info} — №{b.id}")
        buttons.append([
            InlineKeyboardButton(
                text=f"#{b.id} {tm} {svc_name}",
                callback_data=f"astatus_{b.id}",
            )
        ])

    await message.answer("\n".join(lines))
    await message.answer(
        "Выберите запись для смены статуса:" if lang == "ru" else "Оберіть запис для зміни статусу:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons),
    )


@router.callback_query(F.data.startswith("astatus_"))
async def admin_set_status(callback: CallbackQuery, db_user, t) -> None:
    if not _is_admin(db_user.telegram_id):
        await callback.answer(t("admin_only"), show_alert=True)
        return

    booking_id = int(callback.data.split("_")[1])

    from app.keyboards.inline import status_kb
    lang = db_user.language.value
    label = t("admin_set_status", id=booking_id)
    await callback.message.edit_text(label, reply_markup=status_kb(booking_id))
    await callback.answer()


@router.callback_query(F.data.startswith("status_"))
async def apply_status(callback: CallbackQuery, db_user, t) -> None:
    if not _is_admin(db_user.telegram_id):
        await callback.answer(t("admin_only"), show_alert=True)
        return

    parts = callback.data.split("_")
    booking_id = int(parts[1])
    new_status = BookingStatus(parts[2])

    async with SessionMaker() as session:
        booking = await session.get(Booking, booking_id)
        if not booking:
            await callback.answer(t("error"), show_alert=True)
            return
        old_status = booking.status
        booking.status = new_status
        await session.commit()

        if booking.user.telegram_id:
            from app.i18n.loader import gettext
            client_lang = booking.user.language
            def t(key, **kw): return gettext(key, client_lang, **kw)
            status_text = t(f"status_{new_status.value}")
            svc_name = booking.service.name_ru if client_lang == Language.RU else booking.service.name_ua
            d = booking.scheduled_at.strftime("%d.%m.%Y")
            tm = booking.scheduled_at.strftime("%H:%M")
            try:
                await callback.bot.send_message(
                    booking.user.telegram_id,
                    t("status_changed", id=booking.id, status_icon="", status=status_text,
                       service=svc_name, date=d, time=tm),
                )
            except Exception:
                pass

    await callback.message.edit_text(
        f"✅ Статус записи №{booking_id} → {new_status.value}",
        reply_markup=None,
    )
    await callback.answer()

    if new_status == BookingStatus.DONE:
        from app.scheduler.notifications import schedule_review_request
        await schedule_review_request(
            booking_id=booking.id,
            chat_id=booking.user.telegram_id,
            lang=booking.user.language,
        )


@router.message(Command("stats_week"))
async def cmd_stats_week(message: Message, db_user, t) -> None:
    if not _is_admin(db_user.telegram_id):
        await message.answer(t("admin_only"))
        return

    week_ago = datetime.now() - timedelta(days=7)
    async with SessionMaker() as session:
        created = (await session.execute(
            select(func.count()).where(Booking.created_at >= week_ago)
        )).scalar()

        done = (await session.execute(
            select(func.count()).where(
                Booking.status == BookingStatus.DONE,
                Booking.created_at >= week_ago,
            )
        )).scalar()

        cancelled = (await session.execute(
            select(func.count()).where(
                Booking.status == BookingStatus.CANCELLED,
                Booking.created_at >= week_ago,
            )
        )).scalar()

        avg_rating = (await session.execute(
            select(func.avg(Review.rating))
        )).scalar()
        avg_rating = round(avg_rating, 1) if avg_rating else t("admin_no_rating")

    await message.answer(
        t(
            "admin_stats_week",
            created=created,
            done=done,
            cancelled=cancelled,
            avg_rating=avg_rating,
        )
    )
