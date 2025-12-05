import asyncio
import logging

from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError

from .db import get_subscribers, remove_subscriber


async def broadcast_suspicion(bot: Bot, name: str, reason: str):
    """Рассылка обычного подозрения всем подписчикам."""
    await asyncio.sleep(5)  # задержка по ТЗ

    text = (
        "🚨 ВНИМАНИЕ, РОБОТ!\n\n"
        "Обнаружено подозрение:\n"
        f"Кто: <b>{name}</b>\n"
        f"Причина: <i>{reason}</i>\n\n"
        "Продолжайте наблюдение. Человек рядом."
    )

    for chat_id in get_subscribers():
        try:
            await bot.send_message(chat_id, text)
        except TelegramForbiddenError:
            # бот заблокирован / чат удалён — чистим
            remove_subscriber(chat_id)
        except Exception as e:
            logging.warning(f"Не удалось отправить сообщение в чат {chat_id}: {e}")


async def broadcast_cancel(
    bot: Bot,
    user_display: str,
    name: str,
    reason: str,
    exclude_chat_id: int | None = None,
):
    """Рассылка подозрения при отмене репорта (кроме отменившего)."""
    await asyncio.sleep(5)  # задержка по ТЗ

    reason_line = (
        f"Сначала написал в бот «{name} — {reason}», "
        "а потом отменил отправку зачем-то. Подозрительно это."
    )

    text = (
        "🚨 ВНИМАНИЕ, РОБОТ!\n\n"
        "Обнаружено подозрение:\n"
        f"Кто: <b>{user_display}</b>\n"
        f"Причина: <i>{reason_line}</i>\n\n"
        "Продолжайте наблюдение. Человек рядом."
    )

    for chat_id in get_subscribers():
        # 🔴 НЕ рассылаем тому, кто сам отменил донос
        if exclude_chat_id is not None and chat_id == exclude_chat_id:
            continue

        try:
            await bot.send_message(chat_id, text)
        except TelegramForbiddenError:
            remove_subscriber(chat_id)
        except Exception as e:
            logging.warning(f"Не удалось отправить сообщение в чат {chat_id}: {e}")
