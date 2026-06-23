from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.db.models import Document
from sqlalchemy import select


class DocumentRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_document(
        self,
        owner_user_id: int,
        filename: str,
        storage_path: str,
        status: str = "indexed",
    ) -> Document:
        doc = Document(
            owner_user_id=owner_user_id,
            filename=filename,
            storage_path=storage_path,
            status=status,
        )
        self.session.add(doc)
        await self.session.commit()
        await self.session.refresh(doc)
        return doc

    async def mark_failed(self, doc: Document, error: str) -> Document:
        doc.status = "failed"
        doc.error = error
        await self.session.commit()
        await self.session.refresh(doc)
        return doc

    async def mark_indexed(self, doc: Document) -> Document:
        doc.status = "indexed"
        await self.session.commit()
        await self.session.refresh(doc)
        return doc

    async def get_all_documents(self) -> list[Document]:
        result = await self.session.execute(
            select(Document).order_by(Document.created_at.desc())
        )
        return result.scalars().all()

    async def get_document_by_id(self, doc_id: int) -> Document | None:
        result = await self.session.execute(
            select(Document).filter(Document.id == doc_id)
        )
        return result.scalars().first()

    async def get_document_by_filename(self, filename: str) -> Document | None:
        result = await self.session.execute(
            select(Document).filter(Document.filename == filename)
        )
        return result.scalars().first()

    async def delete_document(self, doc: Document) -> None:
        await self.session.delete(doc)
        await self.session.commit()
