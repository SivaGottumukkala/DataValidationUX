"""
Application Configuration
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from typing import List, Literal
import os


class Settings(BaseSettings):
    """Application settings"""

    # Application
    APP_NAME: str = "DataValidationUX"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 4

    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/datavalidation"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_PASSWORD: str = ""

    # GenAI - Claude
    ANTHROPIC_API_KEY: str = ""
    CLAUDE_MODEL: str = "claude-sonnet-4-5-20250929"
    CLAUDE_MAX_TOKENS: int = 8000
    CLAUDE_TEMPERATURE: float = 0.0

    # GenAI - OpenAI
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4"
    OPENAI_MAX_TOKENS: int = 4000

    # Security
    SECRET_KEY: str = "change-this-secret-key-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:3003", "http://localhost:5173"]

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # Validation Settings
    MAX_FILE_SIZE_MB: int = 500
    MAX_ROWS_IN_MEMORY: int = 100000
    CHUNK_SIZE: int = 10000
    PARALLEL_WORKERS: int = 4

    # Fuzzy Matching
    FUZZY_MATCH_THRESHOLD: int = 85
    LEVENSHTEIN_THRESHOLD: float = 0.85
    JARO_WINKLER_THRESHOLD: float = 0.85

    # Tolerance Settings
    DEFAULT_NUMERIC_TOLERANCE_PERCENT: float = 0.01
    DEFAULT_NUMERIC_TOLERANCE_VALUE: float = 0.0001

    # Report Settings
    REPORT_OUTPUT_DIR: str = "./reports"
    REPORT_RETENTION_DAYS: int = 90
    ENABLE_PDF_EXPORT: bool = True
    ENABLE_EXCEL_EXPORT: bool = True

    # Audit
    AUDIT_ENABLED: bool = True
    AUDIT_RETENTION_DAYS: int = 365

    # Performance
    ENABLE_QUERY_CACHE: bool = True
    CACHE_TTL_SECONDS: int = 300
    ENABLE_PARALLEL_PROCESSING: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="allow"
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Ensure report directory exists
        os.makedirs(self.REPORT_OUTPUT_DIR, exist_ok=True)


# Create global settings instance
settings = Settings()
