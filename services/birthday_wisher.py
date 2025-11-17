import requests
import asyncio
from typing import Optional
from datetime import date, datetime, timedelta
from aiogram.types import Message
from core.bot import bot
from database.database import DBStudents
from core.resources import TG_CHAT_ID, BIRTHDAY_WISHER_ENABLED, DEEPSEEK_API_KEY


async def start():
    if not BIRTHDAY_WISHER_ENABLED:
        print("Birthday wisher disabled")
        return
    print("Starting Birthday wisher...")
    asyncio.create_task(daily_task(bot))


def tomorrow():
    now = datetime.now()
    next_day = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    return next_day


async def check_birthday() -> Optional[list[int]]:
    curr_date = f"{str(date.today()).split("-")[2]}.{str(date.today()).split("-")[1]}"
    students = await DBStudents.compareBirthdate(curr_date)
    return students


async def generate_congratulations_text(username) -> str:
    prompt = f"""promt example, real promt removed"""
    try:
        response = requests.post(
        "https://api.deepseek.com/v1/chat/completions", 
        headers={
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 1.3,
            "max_tokens": 250
        }
    )
        response.raise_for_status()
        result = response.json()
        congratulation = result['choices'][0]['message']['content'].strip()
        return congratulation
    except Exception as e:
        print(f"Error with generating congratulation: {e}")


async def daily_task(bot):
    while True:
        target = tomorrow()
        now = datetime.now()
        delta = (target - now).total_seconds()
        await asyncio.sleep(delta)
        students = await check_birthday()
        if students is None:
            pass
        else:
            for student in students:
                username = await DBStudents.getUsernameByID(student)
                if username is not None:
                    congratulation = await generate_congratulations_text(username)
                    await bot.send_message(
                        chat_id=TG_CHAT_ID,
                        text=congratulation,
                        message_thread_id=1
                    )
                else:
                    pass
