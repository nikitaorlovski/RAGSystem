import os
from fastapi import APIRouter, Depends, HTTPException
from dotenv import load_dotenv

load_dotenv()

ADMIN_IDS = set(int(x) for x in os.getenv("ADMIN_TG_IDS", "").split(",") if x.strip().isdigit())

from backend.app.api.deps import get_db_session, get_user_repo, get_current_user_from_body, require_admin
from backend.app.api.schemas import (
    UserCreateRequest,
    RoleUpdateRequest,
    _to_user_response,
)
from backend.app.db.models import User
from backend.app.repositories.users import UserRepository

router = APIRouter(prefix="/users", tags=["users"])


def _cannot_remove_admin(current_user: User, target_user: User) -> bool:
    if current_user.tg_id == target_user.tg_id:
        return True
    if target_user.tg_id in ADMIN_IDS:
        return True
    return False


@router.post("/register")
async def register_user(
    data: UserCreateRequest,
    user_repo: UserRepository = Depends(get_user_repo),
):
    user = await user_repo.get_or_create_user(
        tg_id=data.user_id,
        username=data.username,
        first_name=data.first_name,
        last_name=data.last_name,
    )
    return _to_user_response(user)


@router.post("/admins")
async def list_admins(
    current_user: User = Depends(get_current_user_from_body),
    user_repo: UserRepository = Depends(get_user_repo),
):
    require_admin(current_user)
    admins = await user_repo.get_all_admins()
    return [_to_user_response(a) for a in admins]


@router.patch("/{user_id}/role")
async def update_user_role(
    user_id: int,
    data: RoleUpdateRequest,
    current_user: User = Depends(get_current_user_from_body),
    user_repo: UserRepository = Depends(get_user_repo),
):
    require_admin(current_user)
    user = await user_repo.get_by_tg_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if data.role == "user" and _cannot_remove_admin(current_user, user):
        raise HTTPException(status_code=403, detail="Cannot remove this user from admins")
    if user.role == data.role:
        raise HTTPException(status_code=409, detail=f"User already has role '{data.role}'")
    user.role = data.role
    await user_repo.update_role(user, data.role)
    return _to_user_response(user)


@router.patch("/by-username/{username}/role")
async def update_user_role_by_username(
    username: str,
    data: RoleUpdateRequest,
    current_user: User = Depends(get_current_user_from_body),
    user_repo: UserRepository = Depends(get_user_repo),
):
    require_admin(current_user)
    user = await user_repo.get_by_username(username.lstrip("@"))
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if data.role == "user" and _cannot_remove_admin(current_user, user):
        raise HTTPException(status_code=403, detail="Cannot remove this user from admins")
    if user.role == data.role:
        raise HTTPException(status_code=409, detail=f"User already has role '{data.role}'")
    user.role = data.role
    await user_repo.update_role(user, data.role)
    return _to_user_response(user)


@router.post("/")
async def list_users(
    current_user: User = Depends(get_current_user_from_body),
    user_repo: UserRepository = Depends(get_user_repo),
):
    require_admin(current_user)
    users = await user_repo.get_all_users()
    return [_to_user_response(u) for u in users]