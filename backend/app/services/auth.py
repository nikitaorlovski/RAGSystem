import os
from backend.app.db.models import User
from backend.app.repositories.users import UserRepository


def _admin_ids_from_env() -> set[int]:
    raw = os.getenv("ADMIN_TG_IDS", "")
    ids = set()
    for part in raw.split(","):
        part = part.strip()
        if part.isdigit():
            ids.add(int(part))
    return ids


class AuthService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo
        self.admin_ids = _admin_ids_from_env()

    async def get_or_create_user(
        self,
        tg_id: int,
        username: str | None = None,
        first_name: str | None = None,
        last_name: str | None = None,
    ) -> User:
        user = await self.user_repo.get_by_tg_id(tg_id)
        if user is None:
            role = "admin" if tg_id in self.admin_ids else "user"
            return await self.user_repo.create_user(
                tg_id=tg_id,
                username=username,
                first_name=first_name,
                last_name=last_name,
                role=role,
            )

        # обновляем профиль (удобно)
        if (user.username, user.first_name, user.last_name) != (
            username,
            first_name,
            last_name,
        ):
            user = await self.user_repo.update_profile(
                user, username, first_name, last_name
            )

        return user
