from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import (
    get_db_session,
    get_user_repo,
    get_current_user_from_json,
    require_admin,
)
from backend.app.api.schemas import (
    AddAdminRequest,
    AddAdminByUsernameRequest,
    AdminUserRequest,
    _to_admin_response,
)
from backend.app.db.models import User
from backend.app.repositories.users import UserRepository

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/register")
async def register_user(
    current_user: User = Depends(get_current_user_from_json),
):
    return {"status": "ok", "user_id": current_user.id, "tg_id": current_user.tg_id}


@router.post("/admin_list")
async def list_admins(
    current_user: User = Depends(get_current_user_from_json),
    user_repo: UserRepository = Depends(get_user_repo),
):
    require_admin(current_user)
    admins = await user_repo.get_all_admins()
    return [_to_admin_response(a) for a in admins]


@router.post("/add_admin")
async def add_admin(
    data: AddAdminRequest,
    current_user: User = Depends(get_current_user_from_json),
    user_repo: UserRepository = Depends(get_user_repo),
):
    require_admin(current_user)
    user = await user_repo.get_by_tg_id(data.user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if user.role == "admin":
        raise HTTPException(status_code=409, detail=f"User {data.user_id} already is admin")
    user.role = "admin"
    await user_repo.update_role(user, "admin")
    return {"status": "ok", "message": f"User {data.user_id} is now admin"}


@router.post("/add_admin_by_username")
async def add_admin_by_username(
    data: AddAdminByUsernameRequest,
    current_user: User = Depends(get_current_user_from_json),
    user_repo: UserRepository = Depends(get_user_repo),
):
    require_admin(current_user)
    username = data.username.lstrip("@")
    user = await user_repo.get_by_username(username)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if user.role == "admin":
        raise HTTPException(status_code=409, detail=f"@{username} already is admin")
    user.role = "admin"
    await user_repo.update_role(user, "admin")
    return {"status": "ok", "message": f"@{username} is now admin"}


@router.post("/remove_admin")
async def remove_admin(
    data: AddAdminByUsernameRequest,
    current_user: User = Depends(get_current_user_from_json),
    user_repo: UserRepository = Depends(get_user_repo),
):
    require_admin(current_user)
    username = data.username.lstrip("@")
    user = await user_repo.get_by_username(username)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if current_user.tg_id == user.tg_id:
        raise HTTPException(status_code=403, detail="Cannot remove yourself from admins")
    import os
    from dotenv import load_dotenv
    load_dotenv()
    ADMIN_IDS = set(int(x) for x in os.getenv("ADMIN_TG_IDS", "").split(",") if x.strip().isdigit())
    if user.tg_id in ADMIN_IDS:
        raise HTTPException(status_code=403, detail="Cannot remove super admin")
    user.role = "user"
    await user_repo.update_role(user, "user")
    return {"status": "ok", "message": f"@{username} is now user"}


@router.post("/users_for_notify")
async def get_users_for_notify(
    current_user: User = Depends(get_current_user_from_json),
    user_repo: UserRepository = Depends(get_user_repo),
):
    require_admin(current_user)
    users = await user_repo.get_all_users()
    return [_to_admin_response(u) for u in users]