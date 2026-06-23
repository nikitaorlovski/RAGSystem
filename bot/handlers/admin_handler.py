from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

router = Router()

BACKEND_URL = os.getenv("BACKEND_URL", "").rstrip("/")
if not BACKEND_URL:
    raise RuntimeError("BACKEND_URL is not set")


def _user_payload(message_or_call) -> dict:
    user = message_or_call.from_user
    return {
        "user_id": user.id,
        "username": user.username,
        "first_name": user.first_name,
        "last_name": user.last_name,
    }


def _extract_detail(response: httpx.Response) -> str | None:
    try:
        data = response.json()
        if isinstance(data, dict):
            return data.get("detail")
    except Exception:
        pass
    return None


@router.message(Command("notify"))
async def notify_command(message: Message):
    if not message.text or message.text == "/notify":
        await message.answer("📢 Использование: /notify <текст сообщения>")
        return

    text = message.text[len("/notify") :].strip()
    if not text:
        await message.answer("📢 Использование: /notify <текст сообщения>")
        return

    await message.answer("📢 Отправляю уведомления...")

    try:
        timeout = httpx.Timeout(connect=10.0, read=60.0, write=10.0, pool=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            users_resp = await client.post(
                f"{BACKEND_URL}/admin/users_for_notify",
                json=_user_payload(message),
            )

        if users_resp.status_code == 403:
            await message.answer("⛔ Команда доступна только администратору")
            return
        elif users_resp.status_code != 200:
            await message.answer(f"❌ Ошибка получения списка ({users_resp.status_code})")
            return

        users = users_resp.json()
        if not users:
            await message.answer("❌ Нет пользователей для отправки")
            return

        sender_id = message.from_user.id
        count = 0
        for user in users:
            tg_id = user.get("tg_id")
            if tg_id and tg_id != sender_id:
                try:
                    await message.bot.send_message(chat_id=tg_id, text=f"📢 Уведомление:\n\n{text}")
                    count += 1
                except Exception:
                    pass

        await message.answer(f"📢 Отправлено {count} пользователям")

    except httpx.ConnectError:
        await message.answer("🔌 Не могу подключиться к бэкенду")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@router.message(Command("admin_list"))
async def admin_list_command(message: Message):
    try:
        timeout = httpx.Timeout(connect=10.0, read=30.0, write=10.0, pool=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                f"{BACKEND_URL}/admin/admin_list",
                json=_user_payload(message),
            )

        if response.status_code == 200:
            admins = response.json()
            if not admins:
                await message.answer("Нет администраторов")
                return

            builder = InlineKeyboardBuilder()
            for u in admins:
                name = u.get("first_name") or u.get("username") or "Unknown"
                builder.button(
                    text=f"👤 {name}",
                    callback_data=f"admin_info:{u.get('username') or u.get('tg_id')}"
                )
            builder.adjust(1)

            await message.answer(
                "Администраторы (выберите для управления):",
                reply_markup=builder.as_markup()
            )
        elif response.status_code == 403:
            await message.answer("⛔ Команда доступна только администратору")
        else:
            detail = _extract_detail(response)
            await message.answer(f"❌ Ошибка ({response.status_code}): {detail or 'Неизвестно'}")

    except httpx.ConnectError:
        await message.answer("🔌 Не могу подключиться к бэкенду")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@router.callback_query(lambda c: c.data.startswith("admin_info:"))
async def admin_info_callback(callback: CallbackQuery):
    identifier = callback.data.split(":", 1)[1]
    try:
        timeout = httpx.Timeout(connect=10.0, read=30.0, write=10.0, pool=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                f"{BACKEND_URL}/admin/users_for_notify",
                json=_user_payload(callback),
            )

        if response.status_code != 200:
            await callback.message.edit_text("❌ Не удалось загрузить данные")
            await callback.answer()
            return

        users = response.json()
        user = None
        for u in users:
            if u.get("username") == identifier or str(u.get("tg_id")) == identifier:
                user = u
                break

        if user is None:
            await callback.message.edit_text("❌ Пользователь не найден")
            await callback.answer()
            return

        builder = InlineKeyboardBuilder()
        builder.button(
            text="❌ Снять роль админа",
            callback_data=f"admin_remove:{identifier}"
        )
        builder.button(
            text="◀️ Назад",
            callback_data="admin_list_back"
        )
        builder.adjust(1)

        name = user.get("first_name") or user.get("username") or "Unknown"
        info = (
            f"👤 {name}\n"
            f"TG ID: {user.get('tg_id')}\n"
            f"Username: @{user.get('username') or 'нет'}\n"
            f"Имя: {user.get('first_name') or 'нет'} {user.get('last_name') or ''}"
        )
        await callback.message.edit_text(info, reply_markup=builder.as_markup())
    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {e}")
    await callback.answer()


@router.callback_query(lambda c: c.data == "admin_list_back")
async def admin_list_back_callback(callback: CallbackQuery):
    await callback.answer()
    try:
        timeout = httpx.Timeout(connect=10.0, read=30.0, write=10.0, pool=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                f"{BACKEND_URL}/admin/admin_list",
                json=_user_payload(callback),
            )

        if response.status_code == 200:
            admins = response.json()
            builder = InlineKeyboardBuilder()
            for u in admins:
                name = u.get("first_name") or u.get("username") or "Unknown"
                builder.button(
                    text=f"👤 {name}",
                    callback_data=f"admin_info:{u.get('username') or u.get('tg_id')}"
                )
            builder.adjust(1)
            await callback.message.edit_text(
                "Администраторы (выберите для управления):",
                reply_markup=builder.as_markup()
            )
        else:
            await callback.message.edit_text("❌ Не удалось загрузить список")
    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {e}")


@router.callback_query(lambda c: c.data.startswith("admin_remove:"))
async def admin_remove_callback(callback: CallbackQuery):
    identifier = callback.data.split(":", 1)[1]
    await callback.message.edit_text("⏳ Снимаю роль админа...")
    try:
        timeout = httpx.Timeout(connect=10.0, read=30.0, write=10.0, pool=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                f"{BACKEND_URL}/admin/remove_admin",
                json={**_user_payload(callback), "username": identifier},
            )

        if response.status_code == 200:
            await callback.message.edit_text(f"Роль админа снята с {identifier}")
        elif response.status_code == 409:
            await callback.message.edit_text(f"❌ {identifier} уже не админ")
        elif response.status_code == 403:
            await callback.message.edit_text("⛔ Нельзя снять роль с этого пользователя")
        else:
            await callback.message.edit_text(f"❌ Ошибка ({response.status_code})")
    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {e}")
    await callback.answer()


@router.message(Command("add_admin"))
async def add_admin_command(message: Message):
    args = message.text.split()[1:] if message.text else []
    if len(args) < 1:
        await message.answer(
            "Использование:\n/add_admin @username\n\n"
            "Пользователь должен хотя бы раз написать боту.",
        )
        return

    username = args[0].lstrip("@")
    try:
        timeout = httpx.Timeout(connect=10.0, read=30.0, write=10.0, pool=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                f"{BACKEND_URL}/admin/add_admin_by_username",
                json={**_user_payload(message), "username": username},
            )

        if response.status_code == 200:
            await message.answer(f"@{username} теперь администратор")
        elif response.status_code == 403:
            await message.answer("⛔ Команда доступна только администратору")
        elif response.status_code == 404:
            await message.answer("❌ Пользователь не найден. Он хоть раз писал боту?")
        elif response.status_code == 409:
            await message.answer(f"⚠️ @{username} уже администратор")
        else:
            detail = _extract_detail(response)
            await message.answer(f"❌ Ошибка ({response.status_code}): {detail or 'Неизвестно'}")

    except httpx.ConnectError:
        await message.answer("🔌 Не могу подключиться к бэкенду")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")