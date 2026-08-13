from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.animal_type import AnimalType
from src.models.breed import Breed
from src.repository.breed_repository import BreedRepository


class BreedService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = BreedRepository(db)

    async def list(self) -> list[Breed]:
        return await self.repo.list()

    async def create(self, name: str, animal_type_id: int) -> Breed:
        if not await self.db.get(AnimalType, animal_type_id):
            raise HTTPException(status_code=404, detail="Animal type not found")
        row = await self.repo.create(name.strip(), animal_type_id)
        await self._commit("Breed already exists")
        await self.db.refresh(row)
        return row

    async def update(self, row_id: int, name: str, animal_type_id: int) -> Breed:
        row = await self.repo.get(row_id)
        if not row:
            raise HTTPException(status_code=404, detail="Breed not found")
        if not await self.db.get(AnimalType, animal_type_id):
            raise HTTPException(status_code=404, detail="Animal type not found")
        row.name = name.strip()
        row.animal_type_id = animal_type_id
        await self._commit("Breed already exists")
        await self.db.refresh(row)
        return row

    async def delete(self, row_id: int) -> None:
        row = await self.repo.get(row_id)
        if not row:
            raise HTTPException(status_code=404, detail="Breed not found")
        await self.repo.delete(row)
        await self._commit("Could not delete breed")

    async def _commit(self, message: str) -> None:
        try:
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise HTTPException(status_code=400, detail=message) from exc
