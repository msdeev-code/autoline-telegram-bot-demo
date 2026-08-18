from datetime import datetime, timedelta

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.date import DateTrigger
from sqlalchemy import select

from app.db.engine import SessionMaker
from app.db.models import Booking, BookingStatus, Language
from app.i18n.loader import gettext

scheduler = AsyncIOScheduler()


async def _get_booking(booking_id: int) -> Booking | None:
    async with SessionMaker() as session:
        return (
            await session.execute(select(Booking).where(Booking.id == booking_id))
        ).scalar_one_or_none()


def _service_name(booking: Booking, lang: Language) -> str:
    return booking.service.name_ru if lang == Language.RU else booking.service.name_ua


async def _send(chat_id: int, text: str) -> None:
    try:
        from app.bot import bot
        await bot.send_message(chat_id, text)
    except Exception:
        pass  # пользователь мог заблокировать бота — молча пропускаем


async def schedule_reminders(
    booking_id: int,
    scheduled_at: datetime,
    chat_id: int,
    lang: Language,
) -> None:
    """Напоминания за 24 ч и 2 ч до записи; отменённые записи не напоминаем."""

    async def _remind(key: str) -> None:
        booking = await _get_booking(booking_id)
        if booking is None or booking.status == BookingStatus.CANCELLED:
            return
        await _send(
            chat_id,
            gettext(
                key,
                lang,
                service=_service_name(booking, lang),
                date=scheduled_at.strftime("%d.%m.%Y"),
                time=scheduled_at.strftime("%H:%M"),
            ),
        )

    for hours, key in ((24, "remind_24h"), (2, "remind_2h")):
        run_at = scheduled_at - timedelta(hours=hours)
        if run_at > datetime.now():
            scheduler.add_job(
                _remind,
                trigger=DateTrigger(run_date=run_at),
                args=[key],
                id=f"remind{hours}_{booking_id}",
                replace_existing=True,
            )


async def schedule_review_request(booking_id: int, chat_id: int, lang: Language) -> None:
    """Через 2 часа после статуса «Выполнено» просим оценить визит."""

    async def _ask() -> None:
        booking = await _get_booking(booking_id)
        if booking is None or booking.review is not None:
            return

        from app.keyboards.inline import rating_kb
        try:
            from app.bot import bot
            await bot.send_message(
                chat_id,
                gettext(
                    "review_ask",
                    lang,
                    id=booking.id,
                    service=_service_name(booking, lang),
                ),
                reply_markup=rating_kb(booking_id),
            )
        except Exception:
            pass

    scheduler.add_job(
        _ask,
        trigger=DateTrigger(run_date=datetime.now() + timedelta(hours=2)),
        id=f"review_{booking_id}",
        replace_existing=True,
    )
