from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.deps import get_current_admin, get_current_user
from src.models.user import User
from src.schemas.animal import AnimalCreate, AnimalRead, AnimalUpdate
from src.schemas.animal_type import AnimalTypeCreate, AnimalTypeRead, AnimalTypeUpdate
from src.schemas.auth import ActivationResponse, LoginRequest, RegisterRequest, TokenResponse
from src.schemas.breed import BreedCreate, BreedRead, BreedUpdate
from src.schemas.user import UserRead
from src.schemas.weighting import WeightingCreate, WeightingRead, WeightingUpdate
from src.services.animal_service import AnimalService
from src.services.animal_type_service import AnimalTypeService
from src.services.auth_service import AuthService
from src.services.breed_service import BreedService
from src.services.user_service import UserService
from src.services.weighting_service import WeightingService
from src.services.mock_data import seed_mock_data

router = APIRouter(prefix="/api", tags=["api"])


@router.post("/auth/register", response_model=ActivationResponse)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db)) -> ActivationResponse:
    link = await AuthService(db).register(payload.login, payload.email, payload.password)
    return ActivationResponse(
        message="User created. Activate account with the link sent to email.",
        activation_link=link,
    )


@router.get("/auth/activate/{token}")
async def activate(token: str, db: AsyncSession = Depends(get_db)) -> dict[str, str]:
    await AuthService(db).activate(token)
    return {"message": "User activated"}


@router.post("/auth/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    token = await AuthService(db).login(payload.login, payload.password)
    return TokenResponse(access_token=token)


@router.get("/auth/me", response_model=UserRead)
async def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.get("/animal-types", response_model=list[AnimalTypeRead])
async def list_animal_types(
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[AnimalTypeRead]:
    return await AnimalTypeService(db).list()


@router.post("/animal-types", response_model=AnimalTypeRead)
async def create_animal_type(
    payload: AnimalTypeCreate,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AnimalTypeRead:
    return await AnimalTypeService(db).create(payload.name)


@router.put("/animal-types/{row_id}", response_model=AnimalTypeRead)
async def update_animal_type(
    row_id: int,
    payload: AnimalTypeUpdate,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AnimalTypeRead:
    return await AnimalTypeService(db).update(row_id, payload.name)


@router.delete("/animal-types/{row_id}")
async def delete_animal_type(
    row_id: int,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    await AnimalTypeService(db).delete(row_id)
    return {"message": "Deleted"}


@router.get("/breeds", response_model=list[BreedRead])
async def list_breeds(
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[BreedRead]:
    return await BreedService(db).list()


@router.post("/breeds", response_model=BreedRead)
async def create_breed(
    payload: BreedCreate,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> BreedRead:
    return await BreedService(db).create(payload.name, payload.animal_type_id)


@router.put("/breeds/{row_id}", response_model=BreedRead)
async def update_breed(
    row_id: int,
    payload: BreedUpdate,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> BreedRead:
    return await BreedService(db).update(row_id, payload.name, payload.animal_type_id)


@router.delete("/breeds/{row_id}")
async def delete_breed(
    row_id: int,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    await BreedService(db).delete(row_id)
    return {"message": "Deleted"}


@router.get("/animals", response_model=list[AnimalRead])
async def list_animals(
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[AnimalRead]:
    return await AnimalService(db).list()


@router.post("/animals", response_model=AnimalRead)
async def create_animal(
    payload: AnimalCreate,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AnimalRead:
    return await AnimalService(db).create(payload.model_dump())


@router.put("/animals/{row_id}", response_model=AnimalRead)
async def update_animal(
    row_id: int,
    payload: AnimalUpdate,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AnimalRead:
    return await AnimalService(db).update(row_id, payload.model_dump())


@router.delete("/animals/{row_id}")
async def delete_animal(
    row_id: int,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    await AnimalService(db).delete(row_id)
    return {"message": "Deleted"}


@router.get("/weightings", response_model=list[WeightingRead])
async def list_weightings(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[WeightingRead]:
    return await WeightingService(db).list_for_actor(current_user)


@router.post("/weightings", response_model=WeightingRead)
async def create_weighting(
    payload: WeightingCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> WeightingRead:
    return await WeightingService(db).create(payload.model_dump(), current_user)


@router.put("/weightings/{row_id}", response_model=WeightingRead)
async def update_weighting(
    row_id: int,
    payload: WeightingUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> WeightingRead:
    return await WeightingService(db).update(row_id, payload.model_dump(), current_user)


@router.delete("/weightings/{row_id}")
async def delete_weighting(
    row_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    await WeightingService(db).delete(row_id, current_user)
    return {"message": "Deleted"}


@router.get("/admin/users", response_model=list[UserRead])
async def list_users(
    _: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> list[UserRead]:
    return await UserService(db).list_users()


@router.patch("/admin/users/{user_id}/toggle", response_model=UserRead)
async def toggle_user(
    user_id: int,
    _: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> UserRead:
    return await UserService(db).toggle_active(user_id)


@router.post("/admin/seed-mock")
async def seed_mock(
    _: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, int | bool]:
    return await seed_mock_data(db)
