from pydantic import BaseModel


class UserCreateRequest(BaseModel):
    user_id: int
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None


class AskRequest(BaseModel):
    question: str
    user_id: int
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None


class RoleUpdateRequest(BaseModel):
    role: str


class AddAdminRequest(BaseModel):
    user_id: int


class AddAdminByUsernameRequest(BaseModel):
    username: str


class AdminUserRequest(BaseModel):
    user_id: int
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None


class UserResponse(BaseModel):
    id: int
    tg_id: int
    username: str | None
    first_name: str | None
    last_name: str | None
    role: str
    is_active: bool
    created_at: str


def _to_user_response(user) -> UserResponse:
    return UserResponse(
        id=user.id,
        tg_id=user.tg_id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at.isoformat() if hasattr(user.created_at, "isoformat") else str(user.created_at),
    )


def _to_admin_response(user) -> UserResponse:
    return _to_user_response(user)