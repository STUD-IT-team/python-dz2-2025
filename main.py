import asyncio
from core.bot import dp, bot
from database.database import DBStudents
from handlers.command_handler import router as command_router
from handlers.button_handler import router as button_router
from services.vk_monitor import start as vk_monitor_start
from services.birthday_wisher import start as birthday_wisher_start
from services.student_selector import start as student_selector_start
from core.resources import VK_MONITOR_ENABLED, STUDENT_SELECTOR_ENABLED, BIRTHDAY_WISHER_ENABLED


async def main():
    await DBStudents.init_db()
    dp.include_router(command_router)
    dp.include_router(button_router)
    if VK_MONITOR_ENABLED:
        asyncio.create_task(vk_monitor_start())
    if STUDENT_SELECTOR_ENABLED:
        asyncio.create_task(student_selector_start())
    if BIRTHDAY_WISHER_ENABLED:
        asyncio.create_task(birthday_wisher_start())
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
