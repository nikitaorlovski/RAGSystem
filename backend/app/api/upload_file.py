from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status
import shutil
import os
import asyncio
from concurrent.futures import ThreadPoolExecutor
from backend.app.core.config import RAW_PATH
from backend.app.api.deps import (
    get_current_user_from_upload,
    require_admin,
    get_document_repo,
)
from backend.app.db.models import User
from backend.app.repositories.documents import DocumentRepository
from backend.app.ingestion.ingest import ingest_document

router = APIRouter(prefix="/upload")

ALLOWED_EXTENSIONS = {".txt", ".pdf", ".docx", ".md", ".csv", ".json"}

_executor = ThreadPoolExecutor(max_workers=2)


@router.post("/")
async def upload_file(
    user: User = Depends(get_current_user_from_upload),
    file: UploadFile = File(...),
    doc_repo: DocumentRepository = Depends(get_document_repo),
):
    require_admin(user)
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Неподдерживаемый тип файла. Разрешены: {', '.join(ALLOWED_EXTENSIONS)}",
        )
    existing_doc = await doc_repo.get_document_by_filename(file.filename)

    if existing_doc:
        raise HTTPException(
            status_code=400, detail="Документ с таким именем уже загружен."
        )
    RAW_PATH.mkdir(parents=True, exist_ok=True)
    file_path = RAW_PATH / file.filename
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    db_doc = await doc_repo.create_document(
        owner_user_id=user.id,
        filename=file.filename,
        storage_path=str(file_path),
        status="indexing",
    )

    def _run_ingestion():
        try:
            ingest_document(str(file_path))
            return True, None
        except Exception as e:
            return False, str(e)

    try:
        loop = asyncio.get_event_loop()
        success, error = await loop.run_in_executor(_executor, _run_ingestion)

        if success:
            await doc_repo.mark_indexed(db_doc)
        else:
            print(f"❌ Ошибка индексации: {error}")
            try:
                from backend.app.ingestion.pg_vector_store import delete_vectors_by_source
                delete_vectors_by_source(file.filename)
            except Exception:
                pass
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception:
                pass
            await doc_repo.delete_document(db_doc)
            raise HTTPException(
                status_code=500, detail=f"Ошибка при обработке документа: {error}"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при обработке документа: {str(e)}")

    return {"status": "ok", "filename": file.filename, "user_id": user.tg_id}
