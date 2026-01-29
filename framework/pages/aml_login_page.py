"""AML系统登录页面"""

import asyncio
import allure
from playwright.async_api import Page, expect

from framework.pages.base_page import BasePage
from framework.utils.logger import get_logger
from framework.verification.local_ocr_solver import LocalOCRSolver

logger = get_logger(__name__)


class AMLLoginPage(BasePage):
    """AML系统登录页面对象"""

    # 页面路径（hash路由，由 BasePage 拼接）
    PATH = "#/login"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.captcha_solver = LocalOCRSolver()

        # 语义化定位器
        self.username_input = self.page.get_by_role("textbox", name="账号")
        self.password_input = self.page.get_by_role("textbox", name="密码")
        self.captcha_input = self.page.get_by_role("textbox", name="验证码")
        self.login_button = self.page.get_by_role("button", name="登录")
        # 验证码图片
        self.captcha_image_loc = self.page.locator(
            '.login-code img, img[src*="captcha"], img[alt*="验证码"]'
        )
        # 错误提示定位
        self.error_message_loc = self.page.locator('.el-message--error, .error-msg, [role="alert"]')

    async def navigate(self) -> None:
        """导航到登录页面"""
        logger.info(f"开始导航到AML登录页面，基础URL: {self.base_url}")

        try:
            # 先访问基础URL
            logger.info("访问基础URL...")
            await self.page.goto(
                self.base_url.rstrip('/') + '/',
                wait_until="domcontentloaded",
                timeout=10000
            )
            logger.info("基础URL访问完成")

            # 通过JavaScript设置hash路由
            logger.info("通过JavaScript设置hash路由...")
            await self.page.evaluate("window.location.hash = '#/login';")
            logger.info("hash路由设置完成")

            # 等待hash路由生效
            await self.page.wait_for_timeout(2000)

            # 等待关键元素出现
            logger.info("等待登录页面关键元素...")
            await expect(self.username_input).to_be_visible(timeout=10000)
            logger.info("AML登录页面已加载，关键元素可见")

        except Exception as e:
            logger.error(f"导航到登录页面失败: {e}")
            # 尝试截图以便调试
            await self.screenshot("debug_aml_login_failure")
            raise

    @allure.step("登录AML系统 (带重试)")
    async def login(self, username: str, password: str, max_retries: int = 3) -> None:
        """
        执行登录操作 (包含验证码识别和自动重试)
        """
        logger.info(f"开始登录流程: {username}")

        for attempt in range(1, max_retries + 1):
            logger.info(f"登录尝试第 {attempt} 次")

            # 1. 填写账号密码
            await self.fill(self.username_input, username)
            await self.fill(self.password_input, password)

            # 2. 识别并填写验证码
            await self._handle_captcha()

            # 3. 点击登录
            await self.click(self.login_button)

            # 4. 验证结果
            try:
                # 检查是否有错误提示
                error_elem = self.error_message_loc.first
                if await error_elem.is_visible(timeout=2000):
                    error_text = await error_elem.text_content()
                    logger.warning(f"登录失败提示: {error_text}")

                    if "验证码" in error_text or "错误" in error_text:
                        logger.info("验证码可能错误，刷新重试...")
                        await self._refresh_captcha()
                        continue
                    else:
                        raise ValueError(f"登录失败: {error_text}")

                # 检查登录成功状态
                if await self.verify_login_success():
                    logger.info("登录成功！")
                    return

            except Exception as e:
                if "timeout" in str(e).lower():
                    # 超时可能已经跳转，检查一次成功状态
                    if await self.verify_login_success():
                        return
                logger.error(f"登录过程异常: {e}")
                if attempt == max_retries:
                    raise

        raise Exception(f"登录失败，已重试 {max_retries} 次")

    async def _handle_captcha(self) -> None:
        """内部方法：处理验证码识别"""
        # 确保图片可见
        if not await self.captcha_image_loc.first.is_visible():
            # 兜底逻辑
            img_loc = self.page.locator("img").nth(4)
        else:
            img_loc = self.captcha_image_loc.first

        # 识别
        result = await self.captcha_solver.solve(
            {
                "type": "image",
                "page": self.page,
                "selector": img_loc,  # 传递 Locator 对象
            }
        )

        if result.success:
            logger.info(f"验证码识别成功: {result.result}")
            await self.fill(self.captcha_input, result.result)
        else:
            logger.warning("验证码识别失败，尝试输入默认值")
            await self.fill(self.captcha_input, "1234")

    async def _refresh_captcha(self) -> None:
        """刷新验证码"""
        if await self.captcha_image_loc.first.is_visible():
            await self.captcha_image_loc.first.click()
        else:
            await self.page.locator("img").nth(4).click()
        await asyncio.sleep(1)

    async def verify_login_success(self) -> bool:
        """验证是否登录成功"""
        try:
            # 方案: 检查 URL 是否包含 dashboard 或者不再包含 login
            await self.page.wait_for_url(lambda url: "login" not in url, timeout=5000)
            return True
        except:
            return "login" not in self.page.url
