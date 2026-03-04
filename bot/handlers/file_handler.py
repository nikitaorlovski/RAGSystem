from aiogram import Router, F, types
from aiogram.types import Message
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters import Command
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

UPLOAD_DIR = "storage/raw"
os.makedirs(UPLOAD_DIR, exist_ok=True)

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


def _extract_detail(response: httpx.Response) -> str | None:
    """Try to extract FastAPI-style detail from JSON."""
    try:
        data = response.json()
        if isinstance(data, dict):
            detail = data.get("detail")
            if isinstance(detail, str):
                return detail
            # иногда detail бывает list[dict] при 422
            if isinstance(detail, list) and detail:
                return str(detail[0])
    except Exception:
        return None
    return None


@router.message(F.document)
async def get_new_document(message: Message):
    document = message.document
    file_path = os.path.join(UPLOAD_DIR, document.file_name)

    await message.answer("⬆️ Загружаю документ...")

    file_downloaded = False  # Флаг, что файл был скачан

    try:
        # 1. Скачиваем файл
        await message.bot.download(file=document.file_id, destination=file_path)
        file_downloaded = True  # Помечаем, что файл скачан

        # 2. Отправляем на бэкенд
        timeout = httpx.Timeout(connect=10.0, read=120.0, write=30.0, pool=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            with open(file_path, "rb") as f:
                response = await client.post(
                    f"{BACKEND_URL}/upload/",
                    files={
                        "file": (
                            os.path.basename(file_path),
                            f,
                            "application/octet-stream",
                        )
                    },
                    data=_user_payload(message),
                )

        # --- обработка ответа ---
        if response.status_code == 200:
            await message.answer("✅ Документ принят и проиндексирован")
            # ✅ УСПЕХ - оставляем файл
            file_downloaded = False  # Не удаляем
            return

        # ❌ ОШИБКИ - удаляем файл
        if response.status_code == 403:
            await message.answer(
                "⛔ Загрузка документов доступна только администратору."
            )
        elif response.status_code == 400:
            detail = _extract_detail(response)
            await message.answer(f"⛔ {detail or 'Некорректный запрос'}")
        elif response.status_code == 413:
            await message.answer("📦 Файл слишком большой.")
        elif response.status_code == 500:
            detail = _extract_detail(response)
            await message.answer(f"❌ Ошибка сервера: {detail or 'Неизвестная ошибка'}")
        else:
            detail = _extract_detail(response)
            await message.answer(
                f"❌ Ошибка (HTTP {response.status_code}): {detail or 'Неизвестная ошибка'}"
            )

        # Удаляем файл при ошибке
        if file_downloaded and os.path.exists(file_path):
            try:
                os.remove(file_path)
                print(f"🗑️ Файл удален (ошибка): {file_path}")
            except Exception as e:
                print(f"⚠️ Не удалось удалить файл: {e}")

    except httpx.TimeoutException:
        await message.answer("⏳ Бэкенд долго отвечает. Попробуй ещё раз через минуту.")
        # Удаляем при таймауте
        if file_downloaded and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass

    except httpx.ConnectError:
        await message.answer("🔌 Не могу подключиться к бэкенду. Он точно запущен?")
        # Удаляем при ошибке подключения
        if file_downloaded and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass

    except Exception as e:
        await message.answer(f"❌ Неожиданная ошибка: {e}")
        # Удаляем при любой другой ошибке
        if file_downloaded and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass


@router.message(F.text.regexp(r"^(?!/).+"))
async def handle_question(message: Message):
    question = message.text.strip()
    if not question:
        return

    await message.answer("🔍 Ищу ответ в документах...")

    try:
        timeout = httpx.Timeout(connect=10.0, read=120.0, write=30.0, pool=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                f"{BACKEND_URL}/ask/",
                json={"question": question, **_user_payload(message)},
            )

        if response.status_code == 200:
            try:
                data = response.json()
            except Exception:
                await message.answer("❌ Бэкенд вернул некорректный ответ (не JSON).")
                return

            answer = data.get("answer")
            if not answer:
                await message.answer(
                    "❌ Ответ пустой. Попробуй переформулировать вопрос."
                )
                return

            await message.answer(answer)
            return

        # --- обработка ошибок ---
        if response.status_code == 403:
            # либо user is inactive, либо запрещено
            detail = _extract_detail(response)
            if detail and "inactive" in detail.lower():
                await message.answer("⛔ Ваш доступ отключён.")
            else:
                await message.answer("⛔ У вас нет доступа к этой операции.")
            return

        if response.status_code == 422:
            detail = _extract_detail(response)
            await message.answer(
                "⚠️ Запрос не прошёл проверку. Попробуй ещё раз."
                + (f"\n{detail}" if detail else "")
            )
            return

        detail = _extract_detail(response)
        await message.answer(
            f"❌ Ошибка при обработке запроса (HTTP {response.status_code})."
            + (f"\nПричина: {detail}" if detail else "")
        )

    except httpx.TimeoutException:
        await message.answer("⏳ Бэкенд долго отвечает. Попробуй ещё раз через минуту.")
    except httpx.ConnectError:
        await message.answer("🔌 Не могу подключиться к бэкенду. Он точно запущен?")
    except Exception as e:
        await message.answer(f"❌ Неожиданная ошибка: {e}")


@router.message(Command("documents"))
async def show_documents(message: types.Message):
    try:
        timeout = httpx.Timeout(connect=10.0, read=30.0, write=10.0, pool=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(
                f"{BACKEND_URL}/documents/", params=_user_payload(message)
            )

        if response.status_code == 200:
            documents = response.json()
            if not documents:
                await message.answer("📭 Нет загруженных документов.")
                return

            builder = InlineKeyboardBuilder()
            for doc in documents:
                builder.button(text=doc["filename"], callback_data=f"doc_{doc['id']}")
            builder.adjust(1)

            await message.answer(
                "📄 Список загруженных документов:", reply_markup=builder.as_markup()
            )
            return

        # Обработка ошибок
        if response.status_code == 403:
            await message.answer("⛔ У вас нет доступа к списку документов.")
            return

        detail = _extract_detail(response)
        await message.answer(
            f"❌ Ошибка получения списка (HTTP {response.status_code})"
            + (f": {detail}" if detail else "")
        )

    except httpx.ConnectError:
        await message.answer("🔌 Не могу подключиться к бэкенду")
    except Exception as e:
        await message.answer(f"❌ Неожиданная ошибка: {e}")


@router.callback_query(lambda c: c.data.startswith("doc_"))
async def handle_document_choice(callback_query: types.CallbackQuery):
    await callback_query.answer()  # Убираем "часики"

    doc_id = callback_query.data.split("_")[1]

    try:
        timeout = httpx.Timeout(connect=10.0, read=30.0, write=10.0, pool=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(
                f"{BACKEND_URL}/documents/{doc_id}",
                params=_user_payload(callback_query.message),
            )

        if response.status_code == 200:
            doc = response.json()
            document_info = (
                f"📄 <b>Документ:</b> {doc['filename']}\n"
                f"📊 <b>Статус:</b> {doc['status']}\n"
                f"👤 <b>Владелец ID:</b> {doc['owner_user_id']}\n"
                f"📁 <b>Путь:</b> {doc['storage_path']}"
            )
            await callback_query.message.edit_text(document_info, parse_mode="HTML")
            return

        if response.status_code == 403:
            await callback_query.message.edit_text("⛔ Нет доступа к этому документу")
            return

        if response.status_code == 404:
            await callback_query.message.edit_text("❌ Документ не найден")
            return

        detail = _extract_detail(response)
        await callback_query.message.edit_text(
            f"❌ Ошибка (HTTP {response.status_code})"
            + (f": {detail}" if detail else "")
        )

    except Exception as e:
        await callback_query.message.edit_text(f"❌ Ошибка: {e}")
