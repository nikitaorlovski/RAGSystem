from fastapi import APIRouter, Depends, HTTPException
from backend.app.api.deps import (
    get_document_repo,
    get_current_user_from_query,
    require_admin,
)
from backend.app.db.models import User
from backend.app.repositories.documents import DocumentRepository

router = APIRouter(prefix="/documents")


# Получение списка документов (для админа)
@router.get("/")
async def list_documents(
    current_user: User = Depends(get_current_user_from_query),  # 👈 Добавить
    doc_repo: DocumentRepository = Depends(get_document_repo),
):
    require_admin(current_user)
    documents = await doc_repo.get_all_documents()

    return documents


@router.get("/{doc_id}")
async def get_document(
    doc_id: int, doc_repo: DocumentRepository = Depends(get_document_repo)
):
    document = await doc_repo.get_document_by_id(doc_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return document
