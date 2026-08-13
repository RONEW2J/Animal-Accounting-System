from sqlalchemy import select

from src.core.config import settings
from src.core.security import hash_password
from src.core.database import async_session_maker
from src.models.enums import RoleEnum
from src.models.user import User


async def ensure_default_admin() -> None:
    async with async_session_maker() as session:
        existing = await session.scalar(select(User).where(User.login == settings.default_admin_username))
        if existing:
            return

        admin = User(
            login=settings.default_admin_username,
            email=settings.default_admin_email,
            password_hash=hash_password(settings.default_admin_password),
            is_active=True,
            role=RoleEnum.ADMIN,
            activation_token=None,
        )
        session.add(admin)
        await session.commit()
