from aiogram import Router, F
from aiogram.types import CallbackQuery

from app.db.engine import SessionMaker
from app.db.models import Language
from app.i18n.loader import gettext

router = Router()


@router.callback_query(F.data == "lang_ru")
@router.callback_query(F.data == "lang_ua")
async def set_language(callback: CallbackQuery, db_user) -> None:
    lang = Language(callback.data.split("_")[1])
    db_user.language = lang

    async with SessionMaker() as session:
        session.add(db_user)
        await session.commit()

    def t(key, **kw): return gettext(key, lang, **kw)
    from app.keyboards.reply import main_menu

    await callback.message.edit_text(t("lang_changed"), reply_markup=None)
    await callback.message.answer(t("main_menu"), reply_markup=main_menu(t))
    await callback.answer()
