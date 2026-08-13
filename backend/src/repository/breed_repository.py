from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.breed import Breed


class BreedRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, row_id: int) -> Breed | None:
        return await self.db.get(Breed, row_id)

    async def list(self, skip: int = 0, limit: int = 100) -> list[Breed]:
        rows = await self.db.scalars(select(Breed).offset(skip).limit(limit).order_by(Breed.id))
        return list(rows)

    async def create(self, name: str, animal_type_id: int) -> Breed:
        row = Breed(name=name, animal_type_id=animal_type_id)
        self.db.add(row)
        await self.db.flush()
        return row

    async def delete(self, row: Breed) -> None:
        await self.db.delete(row)
