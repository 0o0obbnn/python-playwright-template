"""仪表盘页面 Page Object"""

import allure
from playwright.async_api import Page

from framework.pages.base_page import BasePage
from framework.utils.logger import get_logger

logger = get_logger(__name__)


class DashboardPage(BasePage):
    """仪表盘页面对象"""
    
    # 页面路径
    PATH = "/dashboard"
    
    # 定位器
    TITLE = "h1.dashboard-title, .page-title"
    WELCOME_MESSAGE = ".welcome-message, [data-testid='welcome']"
    USER_PROFILE = ".user-profile, [data-testid='user-profile']"
    LOGOUT_BUTTON = "button[data-testid='logout'], a[href='/logout']"
    MAIN_CONTENT = ".main-content, main"
    
    def __init__(self, page: Page) -> None:
        super().__init__(page)
    
    @allure.step("打开仪表盘")
    async def navigate(self) -> None:
        """导航到仪表盘"""
        await self.goto(self.PATH)
        await self.wait_for_load_state()
        logger.info("仪表盘已加载")
    
    @allure.step("获取欢迎消息")
    async def get_welcome_message(self) -> str:
        """获取欢迎消息"""
        return await self.get_text(self.WELCOME_MESSAGE)
    
    @allure.step("验证仪表盘加载成功")
    async def verify_dashboard_loaded(self) -> None:
        """验证仪表盘加载成功"""
        await self.assert_visible(self.TITLE)
        await self.assert_visible(self.MAIN_CONTENT)
        logger.info("仪表盘加载验证通过")
    
    @allure.step("退出登录")
    async def logout(self) -> None:
        """退出登录"""
        logger.info("执行退出登录")
        await self.click(self.LOGOUT_BUTTON)
        await self.wait_for_url("/login")
    
    @allure.step("验证用户已登录")
    async def verify_user_logged_in(self) -> None:
        """验证用户已登录"""
        await self.assert_visible(self.USER_PROFILE)
        await self.assert_visible(self.LOGOUT_BUTTON)
        logger.info("用户登录状态验证通过")
