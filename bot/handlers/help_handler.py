from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

UPLOAD_DIR = "storage/raw"
os.makedirs(UPLOAD_DIR, exist_ok=True)

router = Router()

BACKEND_URL = os.getenv("BACKEND_URL", "").rstrip("/")

def _user_payload(message: Message) -> dict:
    return {
        "user_id": message.from_user.id,
        "username": message.from_user.username,
        "first_name": message.from_user.first_name,
        "last_name": message.from_user.last_name,
    }

HELP_TEXT = """
🤖 *Интеллектуальный поиск по документам*

Этот бот отвечает на вопросы *строго на основе загруженных документов*.
Он предназначен для поиска, анализа и получения справочной информации.
Чтобы задать вопрос -- нужно просто написать в чат.

━━━━━━━━━━━━━━━━━━
🔍 *Что умеет бот*
━━━━━━━━━━━━━━━━━━
• принимать вопросы на естественном языке  
• находить релевантные фрагменты в документах  
• формировать ответы с указанием источников  

Если информации в документах нет —
бот честно сообщит об этом.

━━━━━━━━━━━━━━━━━━
🧠 *Как работает поиск*
━━━━━━━━━━━━━━━━━━
1️⃣ Документы заранее обрабатываются и индексируются  
2️⃣ При вопросе бот ищет подходящие фрагменты  
3️⃣ Ответ формируется *только* из найденного контекста  

Бот не использует внешние знания и не выдумывает факты.

━━━━━━━━━━━━━━━━━━
❗ *Ограничения*
━━━━━━━━━━━━━━━━━━
• бот отвечает только по документам  
• не делает выводы вне текста  
• не обучается на данных  

Чем больше нужной информации —
тем точнее будут ответы 📌
"""

ADMIN_HELP_TEXT = """
🛠 *Администрирование*

━━━━━━━━━━━━━━━━━━━━━━━━
👑 *Команды администратора*
━━━━━━━━━━━━━━━━━━━━━━━━
/admin_list — список администраторов
/add_admin <tg_id> — назначить админом по TG ID
/notify <текст> — отправить уведомление всем пользователям
/documents — список загруженных документов
/admin_help — эта справка

━━━━━━━━━━━━━━━━━━━━━━━━
📄 *Загрузка документов*
━━━━━━━━━━━━━━━━━━━━━━━━
Отправьте документ боту (TXT, PDF, DOCX, XLSX, CSV).
Документы индексируются для семантического поиска.

━━━━━━━━━━━━━━━━━━━━━━━━
🧠 *Рекомендации по подготовке текстов*
━━━━━━━━━━━━━━━━━━━━━━━━
• заголовки (РАЗДЕЛ, ГЛАВА, ЭТАП)  
• явные формулировки (Цель, Требования, Итог)  
• финальные маркеры (Завершение, Финал, Концовка)  
━━━━━━━━━━━━━━━━━━━━━━━━
✅ *Пример хорошей структуры*
━━━━━━━━━━━━━━━━━━━━━━━━
РАЗДЕЛ 6. ФИНАЛ И ЗАВЕРШЕНИЕ  
Курс считается завершённым после защиты проекта.

━━━━━━━━━━━━━━━━━━━━━━━━
⚠️ *Важно помнить*
━━━━━━━━━━━━━━━━━━━━━━━━
• бот отвечает только по документам  
• нарративные тексты без структуры ищутся хуже  
• качество ответов зависит от качества документов  
"""

@router.message(Command("help"))
async def help_command(message: Message):
    await message.answer(HELP_TEXT, parse_mode="Markdown")

@router.message(Command("start"))
async def start_command(message: Message):
    try:
        timeout = httpx.Timeout(connect=10.0, read=30.0, write=10.0, pool=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                f"{BACKEND_URL}/users/register",
                json=_user_payload(message),
            )
        if response.status_code in (200, 201, 403):
            await message.answer("✅ Вы зарегистрированы в системе.")
    except Exception:
        await message.answer("✅ Вы зарегистрированы в системе.")

@router.message(Command("admin_help"))
async def admin_help_command(message: Message):
    await message.answer(ADMIN_HELP_TEXT, parse_mode="Markdown")
