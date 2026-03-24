from pydantic_settings import BaseSettings
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseSettings):
    PROJECT_NAME: str = os.getenv("PROJECT_NAME")
    VERSION: str = os.getenv("VERSION")

    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD")

    MAIL_TITLE: str = os.getenv("MAIL_TITLE", "COSIT-TOGO")
    EM_FROM: str = os.getenv("EM_FROM", "noreply@cosittogo.tech")

    SECRET_KEY: str = os.getenv("SECRET_KEY")
    RESEND_API_KEY: str = os.getenv("RESEND_API_KEY")
    ALGORITHM: str = "HS256"
    DB_URL: str = os.getenv("DB_URL")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15"))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "30"))
    ALLOWED_ORIGINS: list = ["*"]
    APP_ENV: str = os.getenv("APP_ENV", "production")
    DEBUG: bool = os.getenv("DEBUG", False)

settings = Settings()
