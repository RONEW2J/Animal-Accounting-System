from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.user import User


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, row_id: int) -> User | None:
        return await self.db.get(User, row_id)

    async def get_by_login(self, login: str) -> User | None:
        return await self.db.scalar(select(User).where(User.login == login))

    async def list(self, skip: int = 0, limit: int = 100) -> list[User]:
        rows = await self.db.scalars(select(User).offset(skip).limit(limit).order_by(User.id))
        return list(rows)

    async def create(self, data: dict) -> User:
        row = User(**data)
        self.db.add(row)
        await self.db.flush()
        return row
