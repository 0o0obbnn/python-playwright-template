"""图形验证码求解器"""

from playwright.async_api import Page
from framework.verification.remote_captcha_service import RemoteCaptchaService
from framework.verification.base_solver import CaptchaResult
from framework.utils.logger import get_logger

logger = get_logger(__name__)


class ImageCaptchaSolver(RemoteCaptchaService):
    """
    图形验证码求解器

    使用远程服务识别图形验证码
    """

    async def solve_and_input(
        self, page: Page, image_selector: str, input_selector: str, submit_selector: str | None = None
    ) -> bool:
        """
        识别并自动输入图形验证码

        Args:
            page: Playwright Page
            image_selector: 验证码图片选择器
            input_selector: 验证码输入框选择器
            submit_selector: 提交按钮选择器（可选）

        Returns:
            bool: 是否成功
        """
        logger.info("开始识别图形验证码")

        # 识别验证码
        result = await self.solve({"type": "image", "page": page, "selector": image_selector})

        if not result.success:
            logger.error(f"验证码识别失败: {result.error}")
            return False

        logger.info(f"验证码识别结果: {result.result}")

        # 输入验证码
        await page.fill(input_selector, result.result)

        # 提交（如果需要）
        if submit_selector:
            await page.click(submit_selector)

        return True
