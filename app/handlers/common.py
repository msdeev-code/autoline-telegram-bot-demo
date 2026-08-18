from datetime import date

from aiogram import F, Router
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy import select

from app.db.engine import SessionMaker
from app.db.models import Booking, Service, ServiceCategory
from app.handlers.booking_fsm import BookingFSM
from app.handlers.my_bookings import build_bookings_view
from app.keyboards.inline import calendar_kb, categories_kb, language_kb
from app.keyboards.reply import main_menu

router = Router()

_MENU_KEYS = (
    "btn_book",
    "btn_my_bookings",
    "btn_prices",
    "btn_contacts",
    "btn_manager",
    "btn_language",
)


def _match_menu_button(text: str, t) -> str | None:
    for key in _MENU_KEYS:
        if text == t(key):
            return key
    return None


@router.message(F.text, StateFilter(None))
async def menu_router(message: Message, db_user, t, state: FSMContext) -> None:
    key = _match_menu_button(message.text, t)
    if key is None:
        await message.answer(t("unknown"))
        return

    if key == "btn_book":
        await start_booking_flow(message, db_user, t, state)

    elif key == "btn_my_bookings":
        text, kb = await build_bookings_view(db_user)
        if text is None:
            await message.answer(t("my_bookings_empty"))
            return
        await message.answer(f"{t('my_bookings_title')}\n\n{text}", reply_markup=kb)

    elif key == "btn_prices":
        await send_prices(message, db_user, t)

    elif key == "btn_contacts":
        await message.answer(t("contacts"))

    elif key == "btn_manager":
        await message.answer(t("manager"))

    elif key == "btn_language":
        await message.answer(t("choose_language"), reply_markup=language_kb())


async def start_booking_flow(message: Message, db_user, t, state: FSMContext) -> None:
    async with SessionMaker() as session:
        categories = (
            await session.execute(select(ServiceCategory).order_by(ServiceCategory.id))
        ).scalars().all()

    if not categories:
        await message.answer(t("error"))
        return

    await state.set_state(BookingFSM.category)
    await state.update_data(lang=db_user.language.value)
    await message.answer(
        t("book_choose_category"),
        reply_markup=categories_kb(categories, db_user.language),
    )


async def send_prices(message: Message, db_user, t) -> None:
    lang = db_user.language.value

    async with SessionMaker() as session:
        categories = (
            await session.execute(select(ServiceCategory).order_by(ServiceCategory.id))
        ).scalars().all()
        services = (
            await session.execute(select(Service).order_by(Service.id))
        ).scalars().all()

    services_by_cat: dict[int, list[Service]] = {}
    for svc in services:
        services_by_cat.setdefault(svc.category_id, []).append(svc)

    lines = [t("prices_title"), ""]
    for cat in categories:
        lines.append(f"📂 {cat.name_ru if lang == 'ru' else cat.name_ua}")
        for svc in services_by_cat.get(cat.id, []):
            name = svc.name_ru if lang == "ru" else svc.name_ua
            duration_label = "мин" if lang == "ru" else "хв"
            lines.append(
                f"  • {name} — от {svc.price_from} до {svc.price_to} грн "
                f"({svc.duration_min} {duration_label})"
            )
        lines.append("")

    await message.answer("\n".join(lines))


@router.callback_query(F.data.startswith("bact_repeat_"))
async def repeat_booking(callback: CallbackQuery, state: FSMContext, db_user, t) -> None:
    booking_id = int(callback.data.split("_")[-1])

    async with SessionMaker() as session:
        booking = await session.get(Booking, booking_id)
        if not booking or booking.user_id != db_user.id:
            await callback.answer(t("error"), show_alert=True)
            return

        await state.update_data(
            category_id=booking.service.category_id,
            service_id=booking.service_id,
            car=booking.car_info,
            phone=booking.phone,
        )

    await state.set_state(BookingFSM.date)
    await callback.message.edit_text(
        t("book_choose_date"),
        reply_markup=calendar_kb(date.today(), db_user.language),
    )
    await callback.answer()
