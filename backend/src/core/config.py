from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Animal Accounting Service"
    app_version: str = "1.0.0"
    debug: bool = Field(default=False, description="Enable debug mode")

    database_url: str = "postgresql+asyncpg://user:password@localhost:5432/animal-pg"
    database_url_sync: str = "postgresql+psycopg2://user:password@localhost:5432/animal-pg"

    jwt_secret_key: str = "JWTTTTTT-SECRET-KEEEEYYYYYERTKEWEF"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60

    activation_token_ttl_hours: int = 24
    backend_base_url: str = "http://localhost:8000"

    smtp_enabled: bool = False
    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = "noreply@example.com"
    smtp_use_tls: bool = False
    seed_mock_on_startup: bool = False

    default_admin_username: str = "admin"
    default_admin_email: str = "admin@example.com"
    default_admin_password: str = "admin123"

    cors_origins: list[str] = ["*"]
    cors_allow_credentials: bool = True
    cors_allow_methods: list[str] = ["*"]
    cors_allow_headers: list[str] = ["*"]

    model_config = {
        "env_file": [".env", "../.env"],
        "env_file_encoding": "utf-8",
        "extra": "ignore",
        "case_sensitive": False,
    }


settings = Settings()
