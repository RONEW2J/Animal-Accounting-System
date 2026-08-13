from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.weighting import Weighting


class WeightingRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, row_id: int) -> Weighting | None:
        return await self.db.get(Weighting, row_id)

    async def list_all(self, skip: int = 0, limit: int = 100) -> list[Weighting]:
        rows = await self.db.scalars(select(Weighting).offset(skip).limit(limit).order_by(Weighting.id))
        return list(rows)

    async def list_for_user(self, user_id: int, skip: int = 0, limit: int = 100) -> list[Weighting]:
        rows = await self.db.scalars(
            select(Weighting).where(Weighting.owner_user_id == user_id).offset(skip).limit(limit).order_by(Weighting.id)
        )
        return list(rows)

    async def create(self, data: dict) -> Weighting:
        row = Weighting(**data)
        self.db.add(row)
        await self.db.flush()
        return row

    async def find_duplicate(self, animal_id: int, weighting_date, exclude_id: int | None = None) -> Weighting | None:
        query = select(Weighting).where(
            Weighting.animal_id == animal_id,
            Weighting.weighting_date == weighting_date,
        )
        if exclude_id is not None:
            query = query.where(Weighting.id != exclude_id)
        return await self.db.scalar(query)

    async def delete(self, row: Weighting) -> None:
        await self.db.delete(row)
