# Módulo de Configuración del Backend, donde se lee y valida las variables de entorno utilizando pydantic-settings:
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "RAIZUL - Sistema de Delimitación Predial"
    API_V1_STR: str = "/api/v1"
    DATABASE_URL: str = "postgresql+psycopg2://raizul_user:raizul_password_2026@db:5432/raizul_db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()