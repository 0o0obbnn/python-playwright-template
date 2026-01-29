"""远程验证码服务集成"""

import base64
import httpx
from typing import Any, Optional

from framework.verification.base_solver import BaseCaptchaSolver, CaptchaResult
from framework.config.verification_config import verification_config
from framework.utils.logger import get_logger

logger = get_logger(__name__)


class RemoteCaptchaService(BaseCaptchaSolver):
    """
    远程验证码识别服务客户端

    假设远程服务提供以下 API：
    - POST /api/captcha/image - 图形验证码识别
    - POST /api/captcha/slider - 滑块验证识别
    """

    def __init__(
        self, service_url: str | None = None, api_key: str | None = None, timeout: int = 30
    ):
        """
        初始化远程服务客户端

        Args:
            service_url: 服务 URL
            api_key: API Key
            timeout: 超时时间（秒）
        """
        self.service_url = service_url or verification_config.REMOTE_SERVICE_URL
        self.api_key = api_key or verification_config.REMOTE_API_KEY
        self.timeout = timeout

        # 初始化 HTTP 客户端
        self.client = httpx.AsyncClient(timeout=self.timeout, headers=self._build_headers())

    def _build_headers(self) -> dict[str, str]:
        """构建请求头"""
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "Playwright-Test-Framework/1.0",
        }

        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        return headers

    def is_supported(self, captcha_type: str) -> bool:
        """检查是否支持该类型"""
        return captcha_type in ["image", "reCAPTCHA", "slider", "hCaptcha"]

    async def solve(self, captcha_info: dict) -> CaptchaResult:
        """
        识别验证码

        Args:
            captcha_info: 验证码信息
                - type: 验证码类型
                - image: 图片（bytes 或 base64）
                - page: Playwright Page（用于获取截图）
                - selector: 元素选择器

        Returns:
            CaptchaResult: 识别结果
        """
        captcha_type = captcha_info.get("type", "")

        if not captcha_type:
            raise ValueError("验证码类型不能为空")

        try:
            # 准备请求数据
            payload = await self._prepare_payload(captcha_info)

            # 调用远程服务
            response = await self._call_remote_service(captcha_type, payload)

            # 解析结果
            return self._parse_response(response)

        except Exception as e:
            logger.error(f"远程验证码识别失败: {e}")
            return CaptchaResult(success=False, result="", error=str(e))

    async def _prepare_payload(self, captcha_info: dict) -> dict[str, Any]:
        """准备请求载荷"""
        image_data = captcha_info.get("image")

        # 如果提供了 Page 和 selector，截图
        if "page" in captcha_info and "selector" in captcha_info:
            page = captcha_info["page"]
            selector = captcha_info["selector"]

            element = page.locator(selector)
            image_data = await element.screenshot()

        image_b64: str
        # 编码为 base64
        if isinstance(image_data, bytes):
            image_b64 = base64.b64encode(image_data).decode()
        elif isinstance(image_data, str):
            image_b64 = image_data
        else:
             # 处理其他情况，或者抛出错误，或者转换
             # 这里简单处理为 str，或者假定是 image object 需要处理
             # 为通过 mypy，假设它是 str 如果不是 bytes
             image_b64 = str(image_data) if image_data is not None else ""

        return {
            "image": image_b64,
            "type": captcha_info.get("type"),
            "metadata": captcha_info.get("metadata", {}),
        }

    async def _call_remote_service(self, captcha_type: str, payload: dict) -> dict[str, Any]:
        """调用远程服务"""
        # 确定端点
        if captcha_type == "image":
            endpoint = "/api/captcha/image"
        elif captcha_type in ["slider", "reCAPTCHA", "hCaptcha"]:
            endpoint = "/api/captcha/slide"
        else:
            raise ValueError(f"不支持的验证码类型: {captcha_type}")

        # 发送请求
        url = f"{self.service_url.rstrip('/')}{endpoint}"
        response = await self.client.post(url, json=payload)

        # 检查响应状态
        response.raise_for_status()

        return dict(response.json())

    def _parse_response(self, response: dict[str, Any]) -> CaptchaResult:
        """解析响应"""
        return CaptchaResult(
            success=response.get("success", False),
            result=response.get("result", ""),
            error=response.get("error"),
            metadata=response.get("metadata"),
        )

    async def close(self) -> None:
        """关闭客户端"""
        await self.client.aclose()

    async def __aenter__(self) -> "RemoteCaptchaService":
        return self

    async def __aexit__(self, exc_type: type[BaseException] | None, exc_val: BaseException | None, exc_tb: Any | None) -> None:
        await self.close()
