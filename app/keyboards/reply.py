from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def main_menu(t: dict) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t("btn_book"))],
            [
                KeyboardButton(text=t("btn_my_bookings")),
                KeyboardButton(text=t("btn_prices")),
            ],
            [
                KeyboardButton(text=t("btn_contacts")),
                KeyboardButton(text=t("btn_manager")),
            ],
            [KeyboardButton(text=t("btn_language"))],
        ],
        resize_keyboard=True,
    )


def share_contact_kb(t: dict) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t("book_share_contact"), request_contact=True)],
            [KeyboardButton(text=t("cancel"))],
        ],
        resize_keyboard=True,
    )


def cancel_kb(t: dict) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t("cancel"))]],
        resize_keyboard=True,
    )
