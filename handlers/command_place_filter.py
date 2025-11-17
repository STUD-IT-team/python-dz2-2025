import asyncio
from core.bot import bot
from aiogram.types import Message
from core.resources import TG_CHAT_ID, TG_BOT_TOPIC_ID


class MessageOnIncorrectPlace(Exception):
    pass


class CommandFilter:
    # Level 0 means that command cannot be executed from anywhere, level 1 — only from TG_BOT_TOPIC_ID in TG_CHAT_ID,
    # level 2 — from any topic in TG_CHAT_ID, level 3 — from any chat except DM, level 99 — only from DM
    @staticmethod
    async def checkCommandExecutedFrom(message: Message, level: int) -> bool:
        if level == 99:
            if message.chat.type == "private":
                return True
            else:
                raise MessageOnIncorrectPlace("Эту команду можно вызвать только из личных сообщений.")
        if level == 0:
            raise MessageOnIncorrectPlace("Эту команду нельзя использовать нигде.")

        if message.chat.type == "private":
            raise MessageOnIncorrectPlace("Эту команду нельзя вызвать из личных сообщений.")

        if 1 <= level < 3:
            if message.chat.id != TG_CHAT_ID:
                raise MessageOnIncorrectPlace("Эту команду нельзя вызвать из этого чата.")
            if level == 1:
                if message.message_thread_id != TG_BOT_TOPIC_ID:
                    raise MessageOnIncorrectPlace("Эту команду нельзя вызвать из этого топика, воспользуйтесь бот топиком.")
                    
        return True
