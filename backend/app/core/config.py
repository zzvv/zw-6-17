import os
from pydantic_settings import BaseSettings

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

class Settings(BaseSettings):
    APP_NAME: str = "Housekeeping Service Platform"
    DATABASE_URL: str = "mysql+pymysql://root:root@localhost:3306/housekeeping_db?charset=utf8mb4"
    SECRET_KEY: str = "housekeeping-secret-key-2024-very-long-and-secure"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    UPLOAD_DIR: str = os.path.join(BASE_DIR, 'uploads')
    UPLOAD_URL_PREFIX: str = "/uploads"

    class Config:
        env_file = ".env"

settings = Settings()
