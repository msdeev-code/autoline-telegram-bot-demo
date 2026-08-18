from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message
from sqlalchemy import select

from app.db.engine import SessionMaker
from app.db.models import Review
from app.keyboards.inline import InlineKeyboardButton, InlineKeyboardMarkup
from app.keyboards.reply import main_menu

router = Router()


class ReviewFSM(StatesGroup):
    rating = State()
    comment = State()


@router.callback_query(F.data.startswith("rate_"))
async def save_rating(callback: CallbackQuery, state: FSMContext, t) -> None:
    _, booking_id, rating = callback.data.split("_")

    await state.update_data(booking_id=int(booking_id), rating=int(rating))
    await state.set_state(ReviewFSM.comment)

    await callback.message.edit_text(
        t("review_ask_comment"),
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text=t("review_skip"), callback_data="review_skip")]
            ]
        ),
    )
    await callback.answer()


@router.callback_query(ReviewFSM.comment, F.data == "review_skip")
async def skip_comment(callback: CallbackQuery, state: FSMContext, t) -> None:
    await _save_review(callback, state, None, t)


@router.message(ReviewFSM.comment, F.text)
async def write_comment(message: Message, state: FSMContext, t) -> None:
    await _save_review(message, state, message.text, t)


async def _save_review(event, state: FSMContext, comment: str | None, t) -> None:
    data = await state.get_data()

    async with SessionMaker() as session:
        exists = (
            await session.execute(
                select(Review).where(Review.booking_id == data["booking_id"])
            )
        ).scalar_one_or_none()
        if exists is None:
            session.add(
                Review(
                    booking_id=data["booking_id"],
                    rating=data["rating"],
                    comment=comment,
                )
            )
            await session.commit()

    await state.clear()

    if isinstance(event, CallbackQuery):
        await event.message.edit_text(t("review_thanks"))
        await event.message.answer(t("main_menu"), reply_markup=main_menu(t))
        await event.answer()
    else:
        await event.answer(t("review_thanks"))
        await event.answer(t("main_menu"), reply_markup=main_menu(t))
