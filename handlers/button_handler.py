import asyncio
from aiogram import Router, types
from aiogram.types import Message, InlineKeyboardMarkup
from core.bot import bot
from core.resources import TG_CHAT_ID
from database.database import DBStudents


router = Router()

def confirmation_buttons(inputCommand: str) -> types.InlineKeyboardMarkup:
    return types.InlineKeyboardMarkup(inline_keyboard=[
        [
            types.InlineKeyboardButton(text="✅Да", callback_data=f"confirm_{inputCommand}"), 
            types.InlineKeyboardButton(text="❌Нет", callback_data=f"cancel_command")
        ]
    ])


@router.callback_query(lambda c: c.data.startswith("confirm_"))
async def handle_confirm(callback_query: types.CallbackQuery):
    inputCommand = callback_query.data.split("_", 1)[1]
    match inputCommand:
        case "all":
            allstudents = await DBStudents.getAllUsernames()
            await callback_query.message.edit_text(allstudents)
        case "firstsg":
            firstsgstudents = await DBStudents.getUsernamesInRange(end_num=9)
            await callback_query.message.edit_text(firstsgstudents)
        case "secondsg":
            secondsgstudents = await DBStudents.getUsernamesInRange(start_num=10)
            await callback_query.message.edit_text(secondsgstudents)
        case "weaksg":
            weaksgstudents = await DBStudents.getWeakSubgroupUsernames()
            await callback_query.message.edit_text(weaksgstudents)
        case "strongsg":
            strongsgstudents = await DBStudents.getStrongSubgroupUsernames()
            await callback_query.message.edit_text(strongsgstudents)
        case _:
            await callback_query.message.edit_text("Error determining command type")


@router.callback_query(lambda c: c.data == "cancel_command")
async def handle_cancel_button(callback_query: types.CallbackQuery):
    await callback_query.message.delete()
