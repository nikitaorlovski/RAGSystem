from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

router = Router()

BACKEND_URL = os.getenv("BACKEND_URL", "").rstrip("/")
if not BACKEND_URL:
    raise RuntimeError("BACKEND_URL is not set")


def _user_payload(message: Message) -> dict:
    return {
        "user_id": message.from_user.id,
        "username": message.from_user.username,
        "first_name": message.from_user.first_name,
        "last_name": message.from_user.last_name,
    }


@router.message(Command("notify"))
async def notify_command(message: Message):
    if not message.text or message.text == "/notify":
        await message.answer("📢 Использование: /notify <текст сообщения>")
        return

    text = message.text[len("/notify") :].strip()
    if not text:
        await message.answer("📢 Использование: /notify <текст сообщения>")
        return

    try:
        timeout = httpx.Timeout(connect=10.0, read=60.0, write=10.0, pool=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                f"{BACKEND_URL}/broadcast/",
                json={"message": text},
                params=_user_payload(message),
            )

        if response.status_code == 200:
            data = response.json()
            count = data.get("recipients_count", 0)
            await message.answer(f"📢 Сообщение отправлено {count} пользователям")
        elif response.status_code == 403:
            await message.answer("⛔ Команда доступна только администратору")
        else:
            await message.answer(f"❌ Ошибка (HTTP {response.status_code})")

    except httpx.ConnectError:
        await message.answer("🔌 Не могу подключиться к бэкенду")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@router.message(Command("users"))
async def users_command(message: Message):
    try:
        timeout = httpx.Timeout(connect=10.0, read=30.0, write=10.0, pool=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(
                f"{BACKEND_URL}/users/",
                params=_user_payload(message),
            )

        if response.status_code == 200:
            users = response.json()
            if not users:
                await message.answer("📋 Нет пользователей")
                return

            lines = ["📋 <b>Пользователи:</b>"]
            for u in users:
                status = "🟢" if u.get("is_active") else "🔴"
                role = "👑" if u.get("role") == "admin" else "👤"
                name = u.get("first_name") or u.get("username") or "Unknown"
                lines.append(
                    f"{status}{role} <b>{name}</b> (ID: {u.get('id')}, TG: {u.get('tg_id')}) "
                    f"- {u.get('role')}"
                )

            await message.answer("\n".join(lines), parse_mode="HTML")
        elif response.status_code == 403:
            await message.answer("⛔ Команда доступна только администратору")
        else:
            await message.answer(f"❌ Ошибка (HTTP {response.status_code})")

    except httpx.ConnectError:
        await message.answer("🔌 Не могу подключиться к бэкенду")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@router.message(Command("promote"))
async def promote_command(message: Message):
    args = message.text.split()[1:] if message.text else []
    if len(args) < 1:
        await message.answer(
            "👑 <b>Использование:</b>\n/promote <user_id>\n\n"
            "Список пользователей: /users",
            parse_mode="HTML",
        )
        return

    try:
        user_id = int(args[0])
    except ValueError:
        await message.answer("❌ user_id должен быть числом")
        return

    try:
        timeout = httpx.Timeout(connect=10.0, read=30.0, write=10.0, pool=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.patch(
                f"{BACKEND_URL}/users/{user_id}/role",
                params={**_user_payload(message), "new_role": "admin"},
            )

        if response.status_code == 200:
            await message.answer(f"👑 Пользователю {user_id} присвоена роль admin")
        elif response.status_code == 403:
            await message.answer("⛔ Команда доступна только администратору")
        elif response.status_code == 404:
            await message.answer("❌ Пользователь не найден")
        else:
            await message.answer(f"❌ Ошибка (HTTP {response.status_code})")

    except httpx.ConnectError:
        await message.answer("🔌 Не могу подключиться к бэкенду")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@router.message(Command("demote"))
async def demote_command(message: Message):
    args = message.text.split()[1:] if message.text else []
    if len(args) < 1:
        await message.answer(
            "👑 <b>Использование:</b>\n/demote <user_id>\n\n"
            "Список пользователей: /users",
            parse_mode="HTML",
        )
        return

    try:
        user_id = int(args[0])
    except ValueError:
        await message.answer("❌ user_id должен быть числом")
        return

    try:
        timeout = httpx.Timeout(connect=10.0, read=30.0, write=10.0, pool=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.patch(
                f"{BACKEND_URL}/users/{user_id}/role",
                params={**_user_payload(message), "new_role": "user"},
            )

        if response.status_code == 200:
            await message.answer(f"👤 Пользователю {user_id} присвоена роль user")
        elif response.status_code == 403:
            await message.answer("⛔ Команда доступна только администратору")
        elif response.status_code == 404:
            await message.answer("❌ Пользователь не найден")
        else:
            await message.answer(f"❌ Ошибка (HTTP {response.status_code})")

    except httpx.ConnectError:
        await message.answer("🔌 Не могу подключиться к бэкенду")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")
