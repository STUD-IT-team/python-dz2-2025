import asyncio
from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from core.bot import bot
from core.resources import TG_CHAT_ID
from database.database import DBStudents
from handlers.button_handler import confirmation_buttons
from handlers.command_place_filter import CommandFilter, MessageOnIncorrectPlace


router = Router()


async def delOrigMessageAndAnswer(message: Message, sended_message: Message, delay: int) -> None:
    await asyncio.sleep(delay)
    await message.delete()
    await sended_message.delete()


@router.message(Command("help"))
async def cmd_help(message: Message):
    try:
        await CommandFilter.checkCommandExecutedFrom(message, 1)
        first_name = await DBStudents.getFirstnameByID(message.from_user.id)
        await message.answer(f"""
Привет, {first_name or message.from_user.first_name}! Вот список и синтаксис всех доступных команд:

• ❓ "<code>/help</code>" — выводит список всех доступных команд, их синтаксис и разрешённые для использования топики. Команда работает только в бот топике.


• 📢 <code>/sg</code> — упоминает подгруппу. Может быть вызвана в любом топике.
    Доступные флаги:
    <code>--type=first</code> — первая подгруппа (как на инженерной геометрии)
    <code>--type=second</code> — вторая подгруппа (как на инженерной геометрии)
    <code>--type=strong</code> — сильная подгруппа по английскому
    <code>--type=weak</code> — слабая подгруппа по английскому
    Альтернативный флаг: <code>-t</code>


• ✏️ "<code>/update_username</code>" — позволяет обновить "<code>@username</code>" пользователя в базе данных. Рекомендуется использовать эту команду только в случае, если вы поменяли имя пользователя. Команда работает только в бот топике.
        """, parse_mode='HTML')
    except MessageOnIncorrectPlace as e:
        sent_msg = await message.answer(f"{e}")
        delOrigMessageAndAnswer(message, sent_msg, 5)


@router.message(Command("all"))
async def cmd_all(message: Message):
    try:
        await CommandFilter.checkCommandExecutedFrom(message, 2)
        await message.answer("Вы уверены, что хотите упомянуть ВСЕХ?", reply_markup=confirmation_buttons("all"))
    except MessageOnIncorrectPlace as e:
        sent_msg = await message.answer(f"{e}")
        delOrigMessageAndAnswer(message, sent_msg, 5)


@router.message(Command("sg"))
async def cmd_sg(message: Message):
    try:
        await CommandFilter.checkCommandExecutedFrom(message, 2)
        if "-t=" in message.text:
            arg = message.text.split("-t=", 1)[1].split()[0]
        elif "--type=" in message.text:
            arg = message.text.split("--type=", 1)[1].split()[0]
        match arg:
            case "first":
                try:
                    await CommandFilter.checkCommandExecutedFrom(message, 2)
                    await message.answer("Вы уверены, что хотите упомянуть всех из ПЕРВОЙ подгруппы?", reply_markup=confirmation_buttons("firstsg"))
                except MessageOnIncorrectPlace as e:
                    sent_msg = await message.answer(f"{e}")
                    delOrigMessageAndAnswer(message, sent_msg, 5)
            case "second":
                try:
                    await CommandFilter.checkCommandExecutedFrom(message, 2)
                    await message.answer("Вы уверены, что хотите упомянуть всех из ВТОРОЙ подгруппы?", reply_markup=confirmation_buttons("secondsg"))
                except MessageOnIncorrectPlace as e:
                    sent_msg = await message.answer(f"{e}")
                    delOrigMessageAndAnswer(message, sent_msg, 5)
            case "strong":
                try:
                    await CommandFilter.checkCommandExecutedFrom(message, 2)
                    await message.answer("Вы уверены, что хотите упомянуть всех из СИЛЬНОЙ подгруппы?", reply_markup=confirmation_buttons("strongsg"))
                except MessageOnIncorrectPlace as e:
                    sent_msg = await message.answer(f"{e}")
                    delOrigMessageAndAnswer(message, sent_msg, 5)
            case "weak":
                try:
                    await CommandFilter.checkCommandExecutedFrom(message, 2)
                    await message.answer("Вы уверены, что хотите упомянуть всех из СЛАБОЙ подгруппы?", reply_markup=confirmation_buttons("weaksg"))
                except MessageOnIncorrectPlace as e:
                    sent_msg = await message.answer(f"{e}")
                    delOrigMessageAndAnswer(message, sent_msg, 5)
            case _:
                sent_msg = await message.answer(f"Аргумента <code>{arg}</code> для данной команды не существует. Воспользуйтесь командой /help для просмотра синтаксиса всех доступных команд.", parse_mode="HTML")
                delOrigMessageAndAnswer(message, sent_msg, 10)
    except MessageOnIncorrectPlace as e:
        sent_msg = await message.answer(f"{e}")
        delOrigMessageAndAnswer(message, sent_msg, 5)


@router.message(Command("update_username"))
async def cmd_update_username(message: Message):
    try:
        await CommandFilter.checkCommandExecutedFrom(message, 1)
        if not message.from_user.username:
            await message.answer("У вас нет @username — невозможно обновить.")
            return
        curr_id = message.from_user.id
        curr_username = f"@{message.from_user.username}"
        student_username = await DBStudents.getUsernameByID(curr_id)
        if student_username is None:
            await message.answer("Вы не находитесь в списке студентов.")
            return
        if student_username == curr_username:
            await message.answer("Username не нуждается в обновлении.")
            return
        await DBStudents.setUsernameByID(curr_id, curr_username)
        await message.answer("Username успешно обновлён.")
    except MessageOnIncorrectPlace as e:
        sent_msg = await message.answer(f"{e}")
        delOrigMessageAndAnswer(message, sent_msg, 5)
