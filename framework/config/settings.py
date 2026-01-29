"""全局配置管理 - 使用Pydantic v2进行配置验证"""

from __future__ import annotations

from enum import Enum
from typing import Optional
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class BrowserType(str, Enum):
    """浏览器类型枚举"""

    CHROMIUM = "chromium"
    FIREFOX = "firefox"
    WEBKIT = "webkit"


class Environment(str, Enum):
    """环境类型枚举"""

    DEV = "dev"
    TEST = "test"
    STAGING = "staging"
    PROD = "prod"


class LogLevel(str, Enum):
    """日志级别枚举"""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


class Settings(BaseSettings):
    """应用全局配置"""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    PROJECT_NAME: str = "Playwright Test Scaffold"
    ENVIRONMENT: Environment = Environment.TEST

    BASE_URL: str = "https://test.example.com"
    API_BASE_URL: str = "https://api.test.example.com"

    BROWSER_TYPE: BrowserType = BrowserType.CHROMIUM
    HEADLESS: bool = True
    SLOW_MO: int = 0

    VIEWPORT_WIDTH: int = 1920
    VIEWPORT_HEIGHT: int = 1080

    DEFAULT_TIMEOUT: int = 30000
    NAVIGATION_TIMEOUT: int = 30000
    ACTION_TIMEOUT: int = 10000

    MAX_RETRIES: int = 2
    RETRY_DELAY: int = 1000

    PARALLEL_WORKERS: int = 4

    SCREENSHOT_ON_FAILURE: bool = True
    VIDEO_ON_FAILURE: bool = True
    TRACE_ON_FAILURE: bool = True

    LOG_LEVEL: LogLevel = LogLevel.INFO
    LOG_DIR: Path = Path("reports/logs")

    TEST_USER_EMAIL: str = "test@example.com"
    TEST_USER_PASSWORD: str = "Test123456!"

    ADMIN_EMAIL: str = "admin@example.com"
    ADMIN_PASSWORD: str = "Admin123456!"

    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "test_db"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "postgres"

    @property
    def database_url(self) -> str:
        """数据库URL"""
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    @property
    def redis_url(self) -> str:
        """Redis URL"""
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    IS_CI: bool = False
    CI_BUILD_ID: Optional[str] = None
    CI_COMMIT_SHA: Optional[str] = None

    SLACK_WEBHOOK_URL: Optional[str] = None
    SENTRY_DSN: Optional[str] = None

    HTTP_PROXY: Optional[str] = None
    HTTPS_PROXY: Optional[str] = None
    IGNORE_HTTPS_ERRORS: bool = True

    DOWNLOAD_DIR: str = "reports/downloads"

    # ----------------------------------------------------------------------------
    # 视觉回归测试配置
    # ----------------------------------------------------------------------------
    VISUAL_SNAPSHOT_DIR: Path = Path("tests/snapshots")
    VISUAL_THRESHOLD: float = 0.2  # 差异阈值 (0.0 - 1.0)
    VISUAL_UPDATE_SNAPSHOTS: bool = False


config = Settings()
