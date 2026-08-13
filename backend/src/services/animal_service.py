from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.animal import Animal
from src.models.breed import Breed
from src.repository.animal_repository import AnimalRepository


class AnimalService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = AnimalRepository(db)

    async def list(self) -> list[Animal]:
        return await self.repo.list()

    async def create(self, data: dict) -> Animal:
        await self._validate_references(data)
        row = await self.repo.create(data)
        await self._commit("Animal with this inventory number already exists")
        await self.db.refresh(row)
        return row

    async def update(self, row_id: int, data: dict) -> Animal:
        row = await self.repo.get(row_id)
        if not row:
            raise HTTPException(status_code=404, detail="Animal not found")

        await self._validate_references(data)

        for key, value in data.items():
            setattr(row, key, value)

        await self._commit("Animal with this inventory number already exists")
        await self.db.refresh(row)
        return row

    async def delete(self, row_id: int) -> None:
        row = await self.repo.get(row_id)
        if not row:
            raise HTTPException(status_code=404, detail="Animal not found")
        await self.repo.delete(row)
        await self._commit("Could not delete animal")

    async def _validate_references(self, data: dict) -> None:
        breed = await self.db.get(Breed, data["breed_id"])
        if not breed:
            raise HTTPException(status_code=404, detail="Breed not found")

        parent_id = data.get("parent_id")
        if parent_id is None:
            return

        parent = await self.repo.get(parent_id)
        if not parent:
            raise HTTPException(status_code=404, detail="Parent animal not found")

        parent_breed = await self.db.get(Breed, parent.breed_id)
        if not parent_breed or parent_breed.animal_type_id != breed.animal_type_id:
            raise HTTPException(status_code=400, detail="Parent animal must have the same animal type")

    async def _commit(self, message: str) -> None:
        try:
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise HTTPException(status_code=400, detail=message) from exc
