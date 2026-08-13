from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.animal import Animal


class AnimalRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, row_id: int) -> Animal | None:
        return await self.db.get(Animal, row_id)

    async def get_by_inventory_number(self, number: str) -> Animal | None:
        return await self.db.scalar(select(Animal).where(Animal.inventory_number == number))

    async def list(self, skip: int = 0, limit: int = 100) -> list[Animal]:
        rows = await self.db.scalars(select(Animal).offset(skip).limit(limit).order_by(Animal.id))
        return list(rows)

    async def create(self, data: dict) -> Animal:
        row = Animal(**data)
        self.db.add(row)
        await self.db.flush()
        return row

    async def delete(self, row: Animal) -> None:
        await self.db.delete(row)
