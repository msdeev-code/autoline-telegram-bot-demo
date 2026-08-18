from aiogram import F, Router
from aiogram.types import CallbackQuery
from sqlalchemy import select

from app.db.engine import SessionMaker
from app.db.models import Service, ServiceCategory

router = Router()


@router.callback_query(F.data == "show_prices")
async def show_prices(callback: CallbackQuery, db_user, t) -> None:
    lang = db_user.language.value

    async with SessionMaker() as session:
        categories = (await session.execute(
            select(ServiceCategory).order_by(ServiceCategory.id)
        )).scalars().all()

    lines = [t("prices_title"), ""]
    for cat in categories:
        name = cat.name_ru if lang == "ru" else cat.name_ua
        lines.append(f"📂 {name}")
        async with SessionMaker() as session:
            services = (await session.execute(
                select(Service).where(Service.category_id == cat.id).order_by(Service.id)
            )).scalars().all()
        for svc in services:
            sname = svc.name_ru if lang == "ru" else svc.name_ua
            lines.append(
                f"  • {sname} — от {svc.price_from} до {svc.price_to} грн ({svc.duration_min} мин)"
            )
        lines.append("")

    from app.keyboards.inline import back_kb
    await callback.message.edit_text("\n".join(lines), reply_markup=back_kb(t))
    await callback.answer()


@router.callback_query(F.data == "back")
async def back_to_menu(callback: CallbackQuery, db_user, t) -> None:
    from app.keyboards.reply import main_menu
    await callback.message.delete()
    await callback.message.answer(t("main_menu"), reply_markup=main_menu(t))
    await callback.answer()
