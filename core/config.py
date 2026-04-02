from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    PROJECT_NAME: str
    VERSION: str

    ADMIN_PASSWORD: str = "password"
    SECRET_KEY: str
    RESEND_API_KEY: str
    ALGORITHM: str = "HS256"

    # Database
    DB_URL: str

    # Tokens
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 3600
    REFRESH_TOKEN_EXPIRE_DAYS: int = 20

    # CORS
    ALLOWED_ORIGINS: List[str] = []

    # Environment
    APP_ENV: str = "production"
    DEBUG: bool = False

    # Email
    MAIL_TITLE: str
    EM_FROM: str

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"

        @classmethod
        def parse_env_var(cls, field_name: str, raw_val: str):
            # Gestion spéciale pour ALLOWED_ORIGINS
            if field_name == "ALLOWED_ORIGINS" and raw_val:
                # Si c'est une chaîne comme "http://a.com,http://b.com"
                if "," in raw_val:
                    return [item.strip() for item in raw_val.split(",")]
                # Si c'est déjà au format JSON comme ["*"]
                try:
                    import json
                    return json.loads(raw_val)
                except:
                    return [raw_val]
            return raw_val


settings = Settings()