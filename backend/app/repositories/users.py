from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.db.models import User


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_tg_id(self, tg_id: int) -> User | None:
        res = await self.session.execute(select(User).where(User.tg_id == tg_id))
        return res.scalar_one_or_none()

    async def get_by_username(self, username: str) -> User | None:
        res = await self.session.execute(
            select(User).where(User.username == username).limit(1)
        )
        return res.scalar_one_or_none()

    async def get_or_create_user(
        self,
        tg_id: int,
        username: str | None = None,
        first_name: str | None = None,
        last_name: str | None = None,
        role: str = "user",
    ) -> User:
        user = await self.get_by_tg_id(tg_id)
        if user is not None:
            if (user.username, user.first_name, user.last_name) != (username, first_name, last_name):
                user = await self.update_profile(user, username, first_name, last_name)
            return user
        return await self.create_user(tg_id, username, first_name, last_name, role)

    async def create_user(
        self,
        tg_id: int,
        username: str | None = None,
        first_name: str | None = None,
        last_name: str | None = None,
        role: str = "user",
    ) -> User:
        user = User(
            tg_id=tg_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
            role=role,
            is_active=True,
        )
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def update_profile(
        self,
        user: User,
        username: str | None,
        first_name: str | None,
        last_name: str | None,
    ) -> User:
        user.username = username
        user.first_name = first_name
        user.last_name = last_name
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def get_by_id(self, user_id: int) -> User | None:
        res = await self.session.execute(select(User).where(User.id == user_id))
        return res.scalar_one_or_none()

    async def get_all_users(self) -> list[User]:
        res = await self.session.execute(select(User).order_by(User.created_at.desc()))
        return list(res.scalars().all())

    async def update_role(self, user: User, role: str) -> User:
        user.role = role
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def set_active(self, user: User, is_active: bool) -> User:
        user.is_active = is_active
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def get_all_admins(self) -> list[User]:
        res = await self.session.execute(
            select(User)
            .where(User.role == "admin")
            .order_by(User.created_at.desc())
        )
        return list(res.scalars().all())
