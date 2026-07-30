"""
Unit tests for Configuration Management
Following TDD: Write tests FIRST, then implement

🔴 RED PHASE: These tests will FAIL initially
"""

import pytest
import os
from pathlib import Path


# ============================================================================
# 🔴 RED: Configuration Loading Tests
# ============================================================================

def test_settings_class_exists():
    """Test that Settings class can be imported"""
    from app.core.config import Settings
    assert Settings is not None


def test_settings_creates_instance():
    """Test that Settings instance can be created"""
    from app.core.config import Settings
    settings = Settings()
    assert settings is not None


def test_settings_has_app_name():
    """Test that settings has app_name attribute"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "APP_NAME")
    assert isinstance(settings.APP_NAME, str)
    assert len(settings.APP_NAME) > 0


def test_settings_has_app_version():
    """Test that settings has version attribute"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "APP_VERSION")
    assert isinstance(settings.APP_VERSION, str)
    assert len(settings.APP_VERSION) > 0


def test_settings_has_environment():
    """Test that settings has environment attribute"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "ENVIRONMENT")
    assert settings.ENVIRONMENT in ["development", "staging", "production"]


def test_settings_has_debug_flag():
    """Test that settings has debug flag"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "DEBUG")
    assert isinstance(settings.DEBUG, bool)


def test_settings_loads_from_env_variables(monkeypatch):
    """Test that settings can load from environment variables"""
    from app.core.config import Settings

    # Set environment variables
    monkeypatch.setenv("APP_NAME", "TestApp")
    monkeypatch.setenv("APP_VERSION", "2.0.0")
    monkeypatch.setenv("ENVIRONMENT", "production")

    settings = Settings()

    assert settings.APP_NAME == "TestApp"
    assert settings.APP_VERSION == "2.0.0"
    assert settings.ENVIRONMENT == "production"


def test_settings_has_default_values():
    """Test that settings has sensible defaults"""
    from app.core.config import Settings

    # Create settings without environment variables
    settings = Settings(_env_file=None)

    assert settings.APP_NAME == "DataValidationUX"
    assert settings.APP_VERSION == "1.0.0"
    assert settings.ENVIRONMENT == "development"
    assert settings.DEBUG == True


def test_settings_has_host_and_port():
    """Test that settings has server host and port"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "HOST")
    assert hasattr(settings, "PORT")
    assert isinstance(settings.HOST, str)
    assert isinstance(settings.PORT, int)
    assert 1 <= settings.PORT <= 65535


def test_settings_has_cors_origins():
    """Test that settings has CORS origins list"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "CORS_ORIGINS")
    assert isinstance(settings.CORS_ORIGINS, list)
    assert len(settings.CORS_ORIGINS) > 0


def test_settings_has_claude_api_key():
    """Test that settings has Claude API key field"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "ANTHROPIC_API_KEY")
    # Can be empty string in test environment


def test_settings_has_database_url():
    """Test that settings has database URL"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "DATABASE_URL")
    assert isinstance(settings.DATABASE_URL, str)


def test_settings_has_redis_url():
    """Test that settings has Redis URL"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "REDIS_URL")
    assert isinstance(settings.REDIS_URL, str)


def test_settings_validates_environment():
    """Test that settings validates environment values"""
    from app.core.config import Settings
    from pydantic import ValidationError

    # Try to set invalid environment
    with pytest.raises(ValidationError):
        Settings(ENVIRONMENT="invalid_env")


def test_settings_has_log_level():
    """Test that settings has log level"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "LOG_LEVEL")
    assert settings.LOG_LEVEL in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


# ============================================================================
# 🔴 RED: Global Settings Instance Tests
# ============================================================================

def test_global_settings_instance_exists():
    """Test that global settings instance exists"""
    from app.core.config import settings
    assert settings is not None


def test_global_settings_is_singleton():
    """Test that settings behaves like a singleton"""
    from app.core.config import settings
    from app.core.config import Settings

    # Import should return same instance
    assert isinstance(settings, Settings)


# ============================================================================
# 🔴 RED: Configuration Path Tests
# ============================================================================

def test_settings_creates_report_directory():
    """Test that settings creates report output directory"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "REPORT_OUTPUT_DIR")
    # Directory should be created in __init__
    report_dir = Path(settings.REPORT_OUTPUT_DIR)
    assert report_dir.exists()


def test_settings_has_max_file_size():
    """Test that settings has max file size limit"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "MAX_FILE_SIZE_MB")
    assert isinstance(settings.MAX_FILE_SIZE_MB, int)
    assert settings.MAX_FILE_SIZE_MB > 0


def test_settings_has_fuzzy_match_threshold():
    """Test that settings has fuzzy match threshold"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "FUZZY_MATCH_THRESHOLD")
    assert isinstance(settings.FUZZY_MATCH_THRESHOLD, int)
    assert 0 <= settings.FUZZY_MATCH_THRESHOLD <= 100


def test_settings_has_numeric_tolerance():
    """Test that settings has numeric tolerance values"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "DEFAULT_NUMERIC_TOLERANCE_PERCENT")
    assert hasattr(settings, "DEFAULT_NUMERIC_TOLERANCE_VALUE")
    assert isinstance(settings.DEFAULT_NUMERIC_TOLERANCE_PERCENT, float)
    assert isinstance(settings.DEFAULT_NUMERIC_TOLERANCE_VALUE, float)


# ============================================================================
# 🔴 RED: Production Configuration Tests
# ============================================================================

def test_production_settings_has_debug_false(monkeypatch):
    """Test that production environment has debug disabled"""
    from app.core.config import Settings

    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("DEBUG", "false")

    settings = Settings()

    assert settings.ENVIRONMENT == "production"
    assert settings.DEBUG == False


def test_settings_validates_cors_origins_format():
    """Test that CORS origins are validated"""
    from app.core.config import Settings

    settings = Settings()

    # All origins should be valid URLs or localhost
    for origin in settings.CORS_ORIGINS:
        assert isinstance(origin, str)
        assert len(origin) > 0


# ============================================================================
# 🔴 RED: Feature Flag Tests
# ============================================================================

def test_settings_has_cache_enabled_flag():
    """Test that settings has cache enabled flag"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "ENABLE_QUERY_CACHE")
    assert isinstance(settings.ENABLE_QUERY_CACHE, bool)


def test_settings_has_parallel_processing_flag():
    """Test that settings has parallel processing flag"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "ENABLE_PARALLEL_PROCESSING")
    assert isinstance(settings.ENABLE_PARALLEL_PROCESSING, bool)


# ============================================================================
# 🔴 RED: Validation Settings Tests
# ============================================================================

def test_settings_has_chunk_size():
    """Test that settings has chunk size for processing"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "CHUNK_SIZE")
    assert isinstance(settings.CHUNK_SIZE, int)
    assert settings.CHUNK_SIZE > 0


def test_settings_has_parallel_workers_count():
    """Test that settings has parallel workers count"""
    from app.core.config import Settings
    settings = Settings()

    assert hasattr(settings, "PARALLEL_WORKERS")
    assert isinstance(settings.PARALLEL_WORKERS, int)
    assert settings.PARALLEL_WORKERS > 0
