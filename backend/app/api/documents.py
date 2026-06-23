import os
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.app.api.deps import get_document_repo, get_current_user_from_body, require_admin, get_db_session
from backend.app.db.models import User, Document
from backend.app.repositories.documents import DocumentRepository
from backend.app.ingestion.pg_vector_store import delete_vectors_by_source

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/")
async def list_documents(
    current_user: User = Depends(get_current_user_from_body),
    doc_repo: DocumentRepository = Depends(get_document_repo),
):
    require_admin(current_user)
    documents = await doc_repo.get_all_documents()
    return documents


@router.get("/{doc_id}")
async def get_document(
    doc_id: int,
    session: AsyncSession = Depends(get_db_session),
    doc_repo: DocumentRepository = Depends(get_document_repo),
):
    document = await doc_repo.get_document_by_id(doc_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    result = await session.execute(
        select(User.username).where(User.id == document.owner_user_id)
    )
    owner_username = result.scalar()

    return {
        "id": document.id,
        "filename": document.filename,
        "storage_path": document.storage_path,
        "status": document.status,
        "error": document.error,
        "created_at": document.created_at,
        "owner_user_id": document.owner_user_id,
        "owner_username": owner_username,
    }


@router.post("/{doc_id}/delete")
async def delete_document(
    doc_id: int,
    current_user: User = Depends(get_current_user_from_body),
    doc_repo: DocumentRepository = Depends(get_document_repo),
):
    require_admin(current_user)
    document = await doc_repo.get_document_by_id(doc_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    filename = document.filename
    storage_path = document.storage_path

    try:
        delete_vectors_by_source(filename)
        print(f"🗑️ Векторы удалены из PGVector: {filename}")
    except Exception as e:
        print(f"⚠️ Не удалось удалить векторы: {e}")

    try:
        if os.path.exists(storage_path):
            os.remove(storage_path)
            print(f"🗑️ Файл удалён с диска: {storage_path}")
    except Exception as e:
        print(f"⚠️ Не удалось удалить файл: {e}")

    try:
        from backend.app.repositories.documents import DocumentRepository as DR
        await doc_repo.delete_document(document)
        print(f"🗑️ Документ удалён из БД: {filename}")
    except Exception as e:
        print(f"⚠️ Не удалось удалить документ из БД: {e}")

    return {"status": "ok", "doc_id": doc_id, "filename": filename}