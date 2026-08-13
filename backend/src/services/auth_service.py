import logging
import secrets
import smtplib
from email.message import EmailMessage

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.core.security import create_access_token, hash_password, verify_password
from src.models.enums import RoleEnum
from src.models.user import User
from src.repository.user_repository import UserRepository

logger = logging.getLogger(__name__)


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.users = UserRepository(db)

    async def register(self, login: str, email: str, password: str) -> str:
        exists = await self.db.scalar(select(User).where(User.login == login))
        if exists:
            raise HTTPException(status_code=409, detail="Login already exists")

        token = secrets.token_urlsafe(32)
        await self.users.create(
            {
                "login": login,
                "email": email,
                "password_hash": hash_password(password),
                "role": RoleEnum.USER,
                "is_active": False,
                "activation_token": token,
            }
        )
        await self._commit("Could not create user")

        activation_link = f"{settings.backend_base_url}/api/auth/activate/{token}"
        self._send_activation_email(email, activation_link)
        return activation_link

    async def activate(self, token: str) -> None:
        user = await self.db.scalar(select(User).where(User.activation_token == token))
        if not user:
            raise HTTPException(status_code=404, detail="Activation token not found")

        user.is_active = True
        user.activation_token = None
        await self._commit("Could not activate user")

    async def login(self, login: str, password: str) -> str:
        user = await self.users.get_by_login(login)
        if not user or not verify_password(password, user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        if not user.is_active:
            raise HTTPException(status_code=403, detail="User is inactive")

        return create_access_token(user.login)

    def _send_activation_email(self, recipient: str, activation_link: str) -> None:
        if not settings.smtp_enabled:
            logger.info("Activation link for %s: %s", recipient, activation_link)
            return

        msg = EmailMessage()
        msg["Subject"] = "Activate your account"
        msg["From"] = settings.smtp_from_email
        msg["To"] = recipient
        msg.set_content(f"Use this link to activate your account: {activation_link}")

        try:
            with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
                if settings.smtp_use_tls:
                    server.starttls()
                if settings.smtp_username and settings.smtp_password:
                    server.login(settings.smtp_username, settings.smtp_password)
                server.send_message(msg)
        except Exception:
            logger.exception("SMTP send failed; link logged: %s", activation_link)

    async def _commit(self, message: str) -> None:
        try:
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise HTTPException(status_code=400, detail=message) from exc
