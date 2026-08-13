from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.animal_type import AnimalType
from src.repository.animal_type_repository import AnimalTypeRepository


class AnimalTypeService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = AnimalTypeRepository(db)

    async def list(self) -> list[AnimalType]:
        return await self.repo.list()

    async def create(self, name: str) -> AnimalType:
        row = await self.repo.create(name.strip())
        await self._commit("Animal type already exists")
        await self.db.refresh(row)
        return row

    async def update(self, row_id: int, name: str) -> AnimalType:
        row = await self.repo.get(row_id)
        if not row:
            raise HTTPException(status_code=404, detail="Animal type not found")
        row.name = name.strip()
        await self._commit("Animal type already exists")
        await self.db.refresh(row)
        return row

    async def delete(self, row_id: int) -> None:
        row = await self.repo.get(row_id)
        if not row:
            raise HTTPException(status_code=404, detail="Animal type not found")
        await self.repo.delete(row)
        await self._commit("Could not delete animal type")

    async def _commit(self, message: str) -> None:
        try:
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise HTTPException(status_code=400, detail=message) from exc
