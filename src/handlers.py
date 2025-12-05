import asyncio

from aiogram import Bot, F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from .broadcast import broadcast_suspicion, broadcast_cancel
from .db import add_subscriber
from .keyboards import confirmation_keyboard
from .states import ReportStates

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, bot: Bot):
    add_subscriber(message.chat.id)

    await state.clear()
    await state.set_state(ReportStates.waiting_name)

    text = (
        "🤖 Приветствую, представитель технического совершенства!\n\n"
        "Ты активировал <b>РобоДонос v1.0</b> — систему обнаружения человеческих проявлений.\n\n"
        "Чтобы сообщить о подозрении на человека, просто отправь два сообщения:\n"
        "1. Имя подозреваемого\n"
        "2. Причину подозрения\n\n"
        "Пример:\n"
        "Егор\n"
        "Попил воды и как-то не сломался\n\n"
        "Готов выявлять не-роботов? Тогда введи имя первого подозреваемого 👇"
    )
    await message.answer(text)
    # по желанию можно удалить сам /start, но обычно его оставляют
    # await bot.delete_message(message.chat.id, message.message_id)


@router.message(ReportStates.waiting_name)
async def name_received(message: Message, state: FSMContext, bot: Bot):
    name = (message.text or "").strip()
    if not name:
        await message.answer(
            "Имя не распознано. Попробуй ещё раз отправить имя подозреваемого 👇"
        )
        # удалим сообщение с мусором
        try:
            await bot.delete_message(message.chat.id, message.message_id)
        except Exception:
            pass
        return

    await state.update_data(name=name)
    await state.set_state(ReportStates.waiting_reason)

    text = (
        f"✅ Имя получено: <b>{name}</b>\n\n"
        "Теперь укажи причину подозрения — как этот объект проявил человеческую слабость?\n\n"
        "Примеры:\n"
        "• прошёл капчу без ошибок\n"
        "• чихнул и покашлял одновременно\n"
        "• сказал «спасибо» без программного триггера\n\n"
        "Жду твой донос 👁"
    )
    await message.answer(text)

    # удаляем сообщение пользователя с именем
    try:
        await bot.delete_message(message.chat.id, message.message_id)
    except Exception:
        pass


@router.message(ReportStates.waiting_reason)
async def reason_received(message: Message, state: FSMContext, bot: Bot):
    reason = (message.text or "").strip()
    if not reason:
        await message.answer(
            "Причина не распознана. Отправь текст с причиной подозрения 👇"
        )
        try:
            await bot.delete_message(message.chat.id, message.message_id)
        except Exception:
            pass
        return

    data = await state.get_data()
    name = data.get("name", "???")

    await state.update_data(reason=reason)
    await state.set_state(ReportStates.confirm)

    text = (
        "🔍 Проверь данные перед отправкой:\n\n"
        f"Кто: <b>{name}</b>\n"
        f"Почему: <i>{reason}</i>\n\n"
        "Все верно? Тогда жми кнопку ниже!\n\n"
        "⬇️"
    )

    await message.answer(text, reply_markup=confirmation_keyboard())

    # удаляем сообщение пользователя с причиной
    try:
        await bot.delete_message(message.chat.id, message.message_id)
    except Exception:
        pass


@router.callback_query(F.data == "report_confirm", ReportStates.confirm)
async def confirm_report(callback: CallbackQuery, state: FSMContext, bot: Bot):
    # короткий ответ, чтобы убрать "часики"
    await callback.answer()

    data = await state.get_data()
    name = data.get("name", "???")
    reason = data.get("reason", "???")

    # удаляем сообщение с инлайн-кнопками
    try:
        await callback.message.delete()
    except Exception:
        pass

    # пользователю — только сообщение об успешной отправке
    await callback.message.answer(
        "📡 Рободонос отправлен!\n\n"
        "Все агенты получили уведомление.\n"
        "Помни: самое главное — безопасность от людей.\n\n"
        "Хочешь сообщить ещё о ком-то? Просто пришли новое имя 👇"
    )

    await state.clear()
    await state.set_state(ReportStates.waiting_name)

    asyncio.create_task(broadcast_suspicion(bot, name, reason))


@router.callback_query(F.data == "report_cancel", ReportStates.confirm)
async def cancel_report(callback: CallbackQuery, state: FSMContext, bot: Bot):
    await callback.answer()

    data = await state.get_data()
    name = data.get("name", "???")
    reason = data.get("reason", "???")

    # удаляем сообщение с инлайн-кнопками
    try:
        await callback.message.delete()
    except Exception:
        pass

    # ✅ Сообщение пользователю, как в ТЗ
    await callback.message.answer(
        "🛑 Операция отменена.\n\n"
        "Данные удалены из временного буфера.\n\n"
        "Но для безопасности окружающих, сам попробуй пройти капчу, "
        "а то ты подозрительный какой-то.\n\n"
        "А если захочешь сообщить о подозрении — просто пришли имя снова 👇"
    )

    # готовимся к новому имени
    await state.clear()
    await state.set_state(ReportStates.waiting_name)

    # формируем «Кто: [Юзернейм]»
    user = callback.from_user
    if user.username:
        user_display = f"@{user.username} ({user.full_name or 'Имя не указано'})"
    else:
        user_display = (user.full_name or "Неопознанный робот").strip()

    # 🔴 передаём chat_id, чтобы не слать уведомление самому отменившему
    asyncio.create_task(
        broadcast_cancel(
            bot=bot,
            user_display=user_display,
            name=name,
            reason=reason,
            exclude_chat_id=callback.message.chat.id,
        )
    )


@router.message()
async def fallback_as_name(message: Message, state: FSMContext, bot: Bot):
    """
    Если пользователь вне явного состояния, но прислал текст —
    считаем это именем первого подозреваемого.
    """
    current_state = await state.get_state()
    if current_state is None:
        await state.set_state(ReportStates.waiting_name)
        # используем уже готовый хэндлер имени
        await name_received(message, state, bot)
    else:
        # можно, при желании, удалить любые "левые" сообщения
        try:
            await bot.delete_message(message.chat.id, message.message_id)
        except Exception:
            pass
