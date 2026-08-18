from datetime import date, datetime, time, timedelta

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message
from sqlalchemy import func, select

from app.config import config
from app.db.engine import SessionMaker
from app.db.models import Booking, BookingStatus, Language, Service, ServiceCategory
from app.keyboards.inline import (
    calendar_kb,
    categories_kb,
    confirm_kb,
    services_kb,
    time_slots_kb,
)
from app.keyboards.reply import cancel_kb, main_menu, share_contact_kb

router = Router()

_WORK_START = time(9, 0)
_WORK_END = time(19, 0)
_SLOT_MINUTES = 60


class BookingFSM(StatesGroup):
    category = State()
    service = State()
    date = State()
    time_slot = State()
    car = State()
    phone = State()
    confirm = State()


def _svc_name(service: Service, lang: Language | str) -> str:
    lang_value = lang.value if isinstance(lang, Language) else lang
    return service.name_ru if lang_value == "ru" else service.name_ua


@router.callback_query(F.data == "start_booking")
async def start_booking(callback: CallbackQuery, state: FSMContext, db_user, t) -> None:
    async with SessionMaker() as session:
        categories = (
            await session.execute(select(ServiceCategory).order_by(ServiceCategory.id))
        ).scalars().all()

    if not categories:
        await callback.message.edit_text(t("error"))
        await callback.answer()
        return

    await state.set_state(BookingFSM.category)
    await state.update_data(lang=db_user.language.value)
    await callback.message.edit_text(
        t("book_choose_category"),
        reply_markup=categories_kb(categories, db_user.language),
    )
    await callback.answer()


@router.callback_query(BookingFSM.category, F.data.startswith("cat_"))
async def choose_category(callback: CallbackQuery, state: FSMContext, db_user, t) -> None:
    cat_id = int(callback.data.split("_")[1])
    await state.update_data(category_id=cat_id)

    async with SessionMaker() as session:
        services = (
            await session.execute(
                select(Service).where(Service.category_id == cat_id).order_by(Service.id)
            )
        ).scalars().all()

    if not services:
        await callback.answer(t("error"), show_alert=True)
        return

    await state.set_state(BookingFSM.service)
    await callback.message.edit_text(
        t("book_choose_service"),
        reply_markup=services_kb(services, db_user.language),
    )
    await callback.answer()


@router.callback_query(BookingFSM.service, F.data.startswith("svc_"))
async def choose_service(callback: CallbackQuery, state: FSMContext, db_user, t) -> None:
    svc_id = int(callback.data.split("_")[1])
    await state.update_data(service_id=svc_id)

    await state.set_state(BookingFSM.date)
    await callback.message.edit_text(
        t("book_choose_date"),
        reply_markup=calendar_kb(date.today(), db_user.language),
    )
    await callback.answer()


@router.callback_query(BookingFSM.date, F.data.startswith("date_"))
async def choose_date(callback: CallbackQuery, state: FSMContext, t) -> None:
    chosen_date = date.fromisoformat(callback.data.split("date_", 1)[1])
    slots = await _available_slots(chosen_date)

    if not slots:
        await callback.answer(t("book_no_slots"), show_alert=True)
        return

    await state.update_data(date=chosen_date.isoformat())
    await state.set_state(BookingFSM.time_slot)
    await callback.message.edit_text(
        t("book_choose_time"), reply_markup=time_slots_kb(slots)
    )
    await callback.answer()


@router.callback_query(BookingFSM.time_slot, F.data.startswith("time_"))
async def choose_time(callback: CallbackQuery, state: FSMContext, t) -> None:
    slot = callback.data.split("time_", 1)[1]
    await state.update_data(time=slot)

    await state.set_state(BookingFSM.car)
    await callback.message.edit_reply_markup()
    await callback.message.answer(t("book_enter_car"), reply_markup=cancel_kb(t))
    await callback.answer()


@router.message(BookingFSM.car, F.text)
async def enter_car(message: Message, state: FSMContext, t) -> None:
    if message.text.strip() == t("cancel"):
        await state.clear()
        await message.answer(t("cancelled"))
        return

    if len(message.text.strip()) < 5:
        await message.answer(t("book_bad_car"))
        return

    await state.update_data(car=message.text.strip())
    await state.set_state(BookingFSM.phone)
    await message.answer(t("book_enter_phone"), reply_markup=share_contact_kb(t))


@router.message(BookingFSM.phone, F.contact)
async def phone_from_contact(message: Message, state: FSMContext, db_user, t) -> None:
    phone = message.contact.phone_number
    if not phone.startswith("+"):
        phone = "+" + phone
    await state.update_data(phone=phone)
    await _show_confirmation(message, state, db_user, t)


@router.message(BookingFSM.phone, F.text)
async def phone_typed(message: Message, state: FSMContext, db_user, t) -> None:
    if message.text.strip() == t("cancel"):
        await state.clear()
        await message.answer(t("cancelled"))
        return

    phone = (
        message.text.strip()
        .replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
    )
    if not phone.startswith("+") or len(phone) < 10:
        await message.answer(t("book_bad_phone"))
        return

    await state.update_data(phone=phone)
    await _show_confirmation(message, state, db_user, t)


async def _show_confirmation(message: Message, state: FSMContext, db_user, t) -> None:
    data = await state.get_data()

    async with SessionMaker() as session:
        svc = await session.get(Service, data["service_id"])

    await state.set_state(BookingFSM.confirm)
    await message.answer(
        t(
            "book_confirm",
            service=_svc_name(svc, db_user.language),
            car=data["car"],
            date=data["date"],
            time=data["time"],
            phone=data["phone"],
        ),
        reply_markup=confirm_kb(),
    )


@router.callback_query(BookingFSM.confirm, F.data == "book_confirm")
async def confirm_booking(callback: CallbackQuery, state: FSMContext, db_user, t) -> None:
    data = await state.get_data()

    async with SessionMaker() as session:
        svc = await session.get(Service, data["service_id"])
        booking = Booking(
            user_id=db_user.id,
            service_id=data["service_id"],
            car_info=data["car"],
            phone=data["phone"],
            scheduled_at=datetime.fromisoformat(f"{data['date']}T{data['time']}:00"),
            status=BookingStatus.PENDING,
        )
        session.add(booking)
        await session.commit()

    await state.clear()

    from app.scheduler.notifications import schedule_reminders
    await schedule_reminders(
        booking_id=booking.id,
        scheduled_at=booking.scheduled_at,
        chat_id=callback.message.chat.id,
        lang=db_user.language,
    )

    await callback.message.edit_text(
        t(
            "book_created",
            service=_svc_name(svc, db_user.language),
            date=data["date"],
            time=data["time"],
        ),
        reply_markup=None,
    )
    await callback.message.answer(t("main_menu"), reply_markup=main_menu(t))
    await callback.answer()


@router.callback_query(BookingFSM.confirm, F.data == "book_cancel")
async def cancel_fsm(callback: CallbackQuery, state: FSMContext, t) -> None:
    await state.clear()
    await callback.message.edit_text(t("cancelled"), reply_markup=None)
    await callback.message.answer(t("main_menu"), reply_markup=main_menu(t))
    await callback.answer()


async def _available_slots(chosen_date: date) -> list[str]:
    """Слоты 9:00–19:00, исключая переполненные (SLOT_CAPACITY) и прошедшие."""
    day_start = datetime.combine(chosen_date, _WORK_START)
    day_end = datetime.combine(chosen_date, _WORK_END)

    async with SessionMaker() as session:
        rows = (
            await session.execute(
                select(Booking.scheduled_at, func.count())
                .where(
                    Booking.scheduled_at >= day_start,
                    Booking.scheduled_at < day_end,
                    Booking.status != BookingStatus.CANCELLED,
                )
                .group_by(Booking.scheduled_at)
            )
        ).all()

    taken = dict(rows)

    slots: list[str] = []
    now = datetime.now()
    cursor = day_start
    while cursor < day_end:
        if taken.get(cursor, 0) < config.slot_capacity and cursor > now:
            slots.append(cursor.strftime("%H:%M"))
        cursor += timedelta(minutes=_SLOT_MINUTES)
    return slots
