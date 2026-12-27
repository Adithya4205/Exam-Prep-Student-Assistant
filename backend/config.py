import os
import secrets
from functools import lru_cache
from dotenv import load_dotenv

load_dotenv()

class Settings:
    APP_NAME = "University Exam Assistant"
    APP_VERSION = "1.1.0"
    DATABASE_URL = os.getenv("DATABASE_URL") or "sqlite:///./study.db"
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY") or secrets.token_urlsafe(40)
    JWT_ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 60
    REFRESH_TOKEN_EXPIRE_DAYS = 7
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
    UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")

@lru_cache()
def get_settings():
    return Settings()
