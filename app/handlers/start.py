from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.db.models import User as DbUser
from app.keyboards.inline import language_kb
from app.keyboards.reply import main_menu

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, db_user: DbUser, t) -> None:
    await message.answer(t("choose_language"), reply_markup=language_kb())


@router.message(Command("menu"))
async def cmd_menu(message: Message, t) -> None:
    await message.answer(t("main_menu"), reply_markup=main_menu(t))


@router.message(Command("language"))
async def cmd_language(message: Message, t) -> None:
    await message.answer(t("choose_language"), reply_markup=language_kb())


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext, t) -> None:
    await state.clear()
    await message.answer(t("cancelled"))
    await message.answer(t("main_menu"), reply_markup=main_menu(t))
