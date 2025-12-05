from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def confirmation_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Отправить рободонос? 🤖",
                    callback_data="report_confirm",
                )
            ],
            [
                InlineKeyboardButton(
                    text="Отмена ❌",
                    callback_data="report_cancel",
                )
            ],
        ]
    )
