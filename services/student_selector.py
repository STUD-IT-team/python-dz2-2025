import asyncio
from random import choice
from random import shuffle
from aiogram.types import Message
from datetime import datetime, timedelta
from core.bot import bot
from core.resources import TG_CHAT_ID, TG_IMPORTANT_TOPIC_ID, ELDER_STUDENT_ID, STUDENT_SELECTOR_ENABLED, STUDENT_SELECTOR_PREFIX_LIST
from database.database import DBStudents


async def start():
    if not STUDENT_SELECTOR_ENABLED:
        print("Student selector disabled")
        return
    print("Starting Student selector...")
    asyncio.create_task(weekly_task(bot))


def next_wednesday_12():
    now = datetime.now()
    days_ahead = (2 - now.weekday()) % 7
    wed = now.replace(hour=12, minute=0, second=0, microsecond=0) + timedelta(days=days_ahead)
    if wed <= now:
        wed += timedelta(weeks=1)
    return wed


async def student_selector() -> list:
    students = await DBStudents.listAllStudentsByFirstnameLastnameAndUsername()
    shuffle(students)
    selected = choice([students[:8], students[9:]])
    elder_student = await DBStudents.listElderStudentByFirstnameLastnameAndUsername()
    return [elder_student] + selected


async def weekly_task(bot):
    while True:
        target = next_wednesday_12()
        now = datetime.now()
        delta = (target - now).total_seconds()
        await asyncio.sleep(delta)
        students = await student_selector()
        lines = [f"{num+1}) {student}" for num, student in enumerate(students)]
        await bot.send_message(
            chat_id=TG_CHAT_ID,
            text=f"{choice(STUDENT_SELECTOR_PREFIX_LIST)} (список идущих на лекции по физике и ТКМ)"+":\n" + "\n".join(lines),
            message_thread_id=TG_IMPORTANT_TOPIC_ID
        )
