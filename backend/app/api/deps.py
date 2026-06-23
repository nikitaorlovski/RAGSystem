from fastapi import Depends, Form, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.db.database import get_db_session
from backend.app.db.models import User
from backend.app.repositories.users import UserRepository
from backend.app.services.auth import AuthService
from backend.app.repositories.documents import DocumentRepository
from backend.app.api.schemas import AskRequest, UserCreateRequest, AdminUserRequest


def get_document_repo(session: AsyncSession = Depends(get_db_session)) -> DocumentRepository:
    return DocumentRepository(session)


def get_user_repo(session: AsyncSession = Depends(get_db_session)) -> UserRepository:
    return UserRepository(session)


def get_auth_service(user_repo: UserRepository = Depends(get_user_repo)) -> AuthService:
    return AuthService(user_repo)


async def get_current_user_from_ask(
    data: AskRequest,
    auth: AuthService = Depends(get_auth_service),
) -> User:
    user = await auth.get_or_create_user(
        tg_id=data.user_id,
        username=data.username,
        first_name=data.first_name,
        last_name=data.last_name,
    )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is inactive")
    return user


async def get_current_user_from_upload(
    user_id: int = Form(...),
    username: str | None = Form(None),
    first_name: str | None = Form(None),
    last_name: str | None = Form(None),
    auth: AuthService = Depends(get_auth_service),
) -> User:
    user = await auth.get_or_create_user(
        tg_id=user_id,
        username=username,
        first_name=first_name,
        last_name=last_name,
    )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is inactive")
    return user


async def get_current_user_from_body(
    data: UserCreateRequest,
    auth: AuthService = Depends(get_auth_service),
) -> User:
    user = await auth.get_or_create_user(
        tg_id=data.user_id,
        username=data.username,
        first_name=data.first_name,
        last_name=data.last_name,
    )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is inactive")
    return user


async def get_current_user_from_query(
    user_id: int,
    username: str | None = None,
    first_name: str | None = None,
    last_name: str | None = None,
    auth: AuthService = Depends(get_auth_service),
) -> User:
    user = await auth.get_or_create_user(
        tg_id=user_id,
        username=username,
        first_name=first_name,
        last_name=last_name,
    )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is inactive")
    return user


async def get_current_user_from_json(
    data: AdminUserRequest,
    user_repo: UserRepository = Depends(get_user_repo),
) -> User:
    user = await user_repo.get_by_tg_id(data.user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is inactive")
    return user


def require_admin(user: User) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
    return user