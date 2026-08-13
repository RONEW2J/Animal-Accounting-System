from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.animal_type import AnimalType


class AnimalTypeRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, row_id: int) -> AnimalType | None:
        return await self.db.get(AnimalType, row_id)

    async def list(self, skip: int = 0, limit: int = 100) -> list[AnimalType]:
        rows = await self.db.scalars(select(AnimalType).offset(skip).limit(limit).order_by(AnimalType.id))
        return list(rows)

    async def create(self, name: str) -> AnimalType:
        row = AnimalType(name=name)
        self.db.add(row)
        await self.db.flush()
        return row

    async def delete(self, row: AnimalType) -> None:
        await self.db.delete(row)
