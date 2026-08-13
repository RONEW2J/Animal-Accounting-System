from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.animal import Animal
from src.models.enums import RoleEnum
from src.models.user import User
from src.models.weighting import Weighting
from src.repository.weighting_repository import WeightingRepository
from src.repository.user_repository import UserRepository


class WeightingService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = WeightingRepository(db)
        self.users = UserRepository(db)

    async def list_for_actor(self, actor: User) -> list[Weighting]:
        if actor.role == RoleEnum.ADMIN:
            return await self.repo.list_all()
        return await self.repo.list_for_user(actor.id)

    async def create(self, data: dict, actor: User) -> Weighting:
        if not await self.db.get(Animal, data["animal_id"]):
            raise HTTPException(status_code=404, detail="Animal not found")

        if actor.role == RoleEnum.ADMIN:
            owner_user_id = data.get("owner_user_id") or actor.id
            if not await self.users.get(owner_user_id):
                raise HTTPException(status_code=404, detail="Owner user not found")
        else:
            owner_user_id = actor.id

        duplicate = await self.repo.find_duplicate(data["animal_id"], data["weighting_date"])
        if duplicate:
            raise HTTPException(status_code=409, detail="Duplicate weighting for this animal and date")

        row = await self.repo.create(
            {
                "animal_id": data["animal_id"],
                "weighting_date": data["weighting_date"],
                "weight_kg": data["weight_kg"],
                "owner_user_id": owner_user_id,
            }
        )
        await self._commit("Could not create weighting")
        await self.db.refresh(row)
        return row

    async def update(self, row_id: int, data: dict, actor: User) -> Weighting:
        row = await self.repo.get(row_id)
        if not row:
            raise HTTPException(status_code=404, detail="Weighting not found")

        if actor.role != RoleEnum.ADMIN and row.owner_user_id != actor.id:
            raise HTTPException(status_code=403, detail="Access denied")

        if not await self.db.get(Animal, data["animal_id"]):
            raise HTTPException(status_code=404, detail="Animal not found")

        if actor.role == RoleEnum.ADMIN and data.get("owner_user_id"):
            if not await self.users.get(data["owner_user_id"]):
                raise HTTPException(status_code=404, detail="Owner user not found")
            row.owner_user_id = data["owner_user_id"]

        duplicate = await self.repo.find_duplicate(data["animal_id"], data["weighting_date"], exclude_id=row_id)
        if duplicate:
            raise HTTPException(status_code=409, detail="Duplicate weighting for this animal and date")

        row.animal_id = data["animal_id"]
        row.weighting_date = data["weighting_date"]
        row.weight_kg = data["weight_kg"]

        await self._commit("Could not update weighting")
        await self.db.refresh(row)
        return row

    async def delete(self, row_id: int, actor: User) -> None:
        row = await self.repo.get(row_id)
        if not row:
            raise HTTPException(status_code=404, detail="Weighting not found")

        if actor.role != RoleEnum.ADMIN and row.owner_user_id != actor.id:
            raise HTTPException(status_code=403, detail="Access denied")

        await self.repo.delete(row)
        await self._commit("Could not delete weighting")

    async def _commit(self, message: str) -> None:
        try:
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise HTTPException(status_code=400, detail=message) from exc
