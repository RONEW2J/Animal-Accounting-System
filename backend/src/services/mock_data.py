from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.security import hash_password
from src.models.animal import Animal
from src.models.animal_type import AnimalType
from src.models.breed import Breed
from src.models.enums import RoleEnum, SexEnum
from src.models.user import User
from src.models.weighting import Weighting


async def seed_mock_data(db: AsyncSession) -> dict[str, int | bool]:
    existing_animals = await db.scalar(select(Animal.id).limit(1))
    if existing_animals:
        return {"created": False, "animal_types": 0, "breeds": 0, "animals": 0, "weightings": 0, "users": 0}

    users_created = 0
    admin_user = await db.scalar(select(User).where(User.login == "admin"))
    if not admin_user:
        admin_user = User(
            login="admin",
            email="admin@example.com",
            password_hash=hash_password("admin123"),
            role=RoleEnum.ADMIN,
            is_active=True,
            activation_token=None,
        )
        db.add(admin_user)
        await db.flush()
        users_created += 1

    test_user = await db.scalar(select(User).where(User.login == "demo_user"))
    if not test_user:
        test_user = User(
            login="demo_user",
            email="demo_user@example.com",
            password_hash=hash_password("demo123"),
            role=RoleEnum.USER,
            is_active=True,
            activation_token=None,
        )
        db.add(test_user)
        await db.flush()
        users_created += 1

    cow = AnimalType(name="Cow")
    horse = AnimalType(name="Horse")
    sheep = AnimalType(name="Sheep")
    db.add_all([cow, horse, sheep])
    await db.flush()

    holstein = Breed(name="Holstein", animal_type_id=cow.id)
    jersey = Breed(name="Jersey", animal_type_id=cow.id)
    arabian = Breed(name="Arabian", animal_type_id=horse.id)
    merino = Breed(name="Merino", animal_type_id=sheep.id)
    db.add_all([holstein, jersey, arabian, merino])
    await db.flush()

    a1 = Animal(
        inventory_number="COW-001",
        sex=SexEnum.FEMALE,
        name="Martha",
        arrival_date=date(2024, 1, 15),
        arrival_age_months=18,
        breed_id=holstein.id,
        parent_id=None,
    )
    a2 = Animal(
        inventory_number="COW-002",
        sex=SexEnum.FEMALE,
        name="Bella",
        arrival_date=date(2024, 3, 10),
        arrival_age_months=14,
        breed_id=jersey.id,
        parent_id=None,
    )
    a3 = Animal(
        inventory_number="HOR-001",
        sex=SexEnum.MALE,
        name="Storm",
        arrival_date=date(2023, 11, 5),
        arrival_age_months=24,
        breed_id=arabian.id,
        parent_id=None,
    )
    db.add_all([a1, a2, a3])
    await db.flush()

    c1 = Animal(
        inventory_number="COW-003",
        sex=SexEnum.FEMALE,
        name="Daisy",
        arrival_date=date(2025, 1, 20),
        arrival_age_months=6,
        breed_id=holstein.id,
        parent_id=a1.id,
    )
    db.add(c1)
    await db.flush()

    w1 = Weighting(animal_id=a1.id, weighting_date=date(2025, 5, 1), weight_kg=520.50, owner_user_id=admin_user.id)
    w2 = Weighting(animal_id=a2.id, weighting_date=date(2025, 5, 1), weight_kg=498.20, owner_user_id=test_user.id)
    w3 = Weighting(animal_id=a3.id, weighting_date=date(2025, 5, 3), weight_kg=430.00, owner_user_id=admin_user.id)
    w4 = Weighting(animal_id=c1.id, weighting_date=date(2025, 5, 8), weight_kg=210.75, owner_user_id=test_user.id)
    db.add_all([w1, w2, w3, w4])

    await db.commit()
    return {"created": True, "animal_types": 3, "breeds": 4, "animals": 4, "weightings": 4, "users": users_created}
