from aiogram import Dispatcher, Bot
from bot.handlers.file_handler import router as file_router
from bot.handlers.help_handler import router as help_router
from bot.handlers.admin_handler import router as admin_router
from dotenv import load_dotenv
import os
import asyncio
import logging

logging.basicConfig(level=logging.INFO)

load_dotenv(dotenv_path="../.env")

dp = Dispatcher()
token = os.getenv("TG_TOKEN")
if not token:
    raise RuntimeError("TG_TOKEN is not set")
bot = Bot(token=token)
dp.include_router(file_router)
dp.include_router(help_router)
dp.include_router(admin_router)


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
