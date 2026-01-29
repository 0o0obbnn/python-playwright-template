"""验证码求解器抽象基类"""

from abc import ABC, abstractmethod
from typing import Optional
from dataclasses import dataclass


@dataclass
class CaptchaResult:
    """验证码识别结果"""

    success: bool
    result: str
    error: Optional[str] = None
    metadata: Optional[dict] = None


class BaseCaptchaSolver(ABC):
    """验证码求解器抽象基类"""

    @abstractmethod
    async def solve(self, captcha_info: dict) -> CaptchaResult:
        """
        识别验证码

        Args:
            captcha_info: 验证码信息字典，包含：
                - type: 验证码类型
                - image: 验证码图片（bytes 或 base64）
                - selector: 元素选择器（滑块验证）
                - ... 其他类型特定参数

        Returns:
            CaptchaResult: 识别结果
        """
        pass

    @abstractmethod
    def is_supported(self, captcha_type: str) -> bool:
        """
        是否支持该类型验证码

        Args:
            captcha_type: 验证码类型

        Returns:
            bool: 是否支持
        """
        pass
