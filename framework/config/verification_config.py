"""验证码服务配置"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class VerificationConfig(BaseSettings):
    """验证码服务配置"""

    model_config = SettingsConfigDict(env_file=".env", env_prefix="CAPTCHA_", extra="ignore")

    # 验证码求解器类型: local 或 remote
    SOLVER_TYPE: str = "local"

    # 本地 OCR 配置
    LOCAL_OCR_ENGINE: str = "ddddocr"  # ddddocr, easyocr, paddleocr
    LOCAL_OCR_MODEL: str = "common"  # common 或 old

    # 远程服务配置
    REMOTE_SERVICE_URL: str = "http://captcha-service.example.com"
    REMOTE_SERVICE_TIMEOUT: int = 30
    REMOTE_API_KEY: str = ""

    # 图形验证码配置
    IMAGE_CAPTCHA_ENABLED: bool = True
    IMAGE_CAPTCHA_MAX_RETRIES: int = 3

    # 滑块验证配置
    SLIDER_CAPTCHA_ENABLED: bool = True
    SLIDER_TRACK_STEPS: int = 30
    SLIDER_TRACK_JITTER: bool = True

    # 缓存配置
    CACHE_ENABLED: bool = True
    CACHE_TTL: int = 3600  # 1小时

    # 重试策略
    RETRY_ON_FAILURE: bool = True
    RETRY_DELAY: float = 1.0


verification_config = VerificationConfig()
