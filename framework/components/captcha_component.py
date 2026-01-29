"""验证码组件封装"""

from typing import Optional
import allure
from playwright.async_api import Page

from framework.components.header import BaseComponent
from framework.config.verification_config import verification_config
from framework.verification.local_ocr_solver import LocalOCRSolver
from framework.verification.image_captcha_solver import ImageCaptchaSolver
from framework.verification.slider_captcha_solver import SliderCaptchaSolver
from framework.utils.logger import get_logger

logger = get_logger(__name__)


class CaptchaComponent(BaseComponent):
    """
    验证码组件

    统一的验证码处理接口，自动识别类型并选择合适的求解器
    """

    def __init__(self, page: Page, root_selector: str = ""):
        """
        初始化验证码组件

        Args:
            page: Playwright Page
            root_selector: 验证码容器选择器
        """
        super().__init__(page, root_selector)

        # 根据配置选择求解器类型
        solver_type = verification_config.SOLVER_TYPE

        # 初始化图形验证码求解器
        if solver_type == "local":
            # 使用本地 OCR
            logger.info(f"初始化本地 OCR 求解器: {verification_config.LOCAL_OCR_ENGINE}")
            self.image_solver = LocalOCRSolver(ocr_type=verification_config.LOCAL_OCR_MODEL)
        else:
            # 使用远程服务
            self.image_solver = ImageCaptchaSolver()

        # 滑块验证使用远程服务
        self.slider_solver = SliderCaptchaSolver()

    @allure.step("处理图形验证码")
    async def solve_image_captcha(
        self, image_selector: str, input_selector: str, submit_selector: Optional[str] = None
    ) -> bool:
        """
        识别并输入图形验证码

        Args:
            image_selector: 验证码图片选择器
            input_selector: 输入框选择器
            submit_selector: 提交按钮选择器（可选）

        Returns:
            bool: 是否成功
        """
        logger.info("开始处理图形验证码")

        return await self.image_solver.solve_and_input(
            self.page, image_selector, input_selector, submit_selector
        )

    @allure.step("处理滑块验证")
    async def solve_slider_captcha(
        self, slider_selector: str, bg_selector: str, verify_selector: Optional[str] = None
    ) -> bool:
        """
        识别并完成滑块验证

        Args:
            slider_selector: 滑块元素选择器
            bg_selector: 背景图选择器
            verify_selector: 验证成功后的元素选择器（可选）

        Returns:
            bool: 是否成功
        """
        logger.info("开始处理滑块验证")

        return await self.slider_solver.solve_and_drag(
            self.page, slider_selector, bg_selector, verify_selector
        )

    @allure.step("自动处理验证码")
    async def auto_solve(self, captcha_config: dict) -> bool:
        """
        自动识别并处理验证码

        Args:
            captcha_config: 验证码配置
                {
                    "type": "image|slider",
                    "image_selector": "...",
                    "input_selector": "...",
                    "slider_selector": "...",
                    "bg_selector": "...",
                    ...
                }

        Returns:
            bool: 是否成功
        """
        captcha_type = captcha_config.get("type")

        if captcha_type == "image":
            return await self.solve_image_captcha(
                captcha_config["image_selector"],
                captcha_config["input_selector"],
                captcha_config.get("submit_selector"),
            )
        elif captcha_type == "slider":
            return await self.solve_slider_captcha(
                captcha_config["slider_selector"],
                captcha_config["bg_selector"],
                captcha_config.get("verify_selector"),
            )
        else:
            logger.error(f"不支持的验证码类型: {captcha_type}")
            return False
