"""仪表盘功能测试用例"""

try:
    import allure
except ImportError:
    # Mock allure when not installed
    class _AllureMock:
        class attachment_type:
            TEXT = "text"
        
        @staticmethod
        def epic(name):
            return lambda x: x
        
        @staticmethod
        def feature(name):
            return lambda x: x
        
        @staticmethod
        def story(name):
            return lambda x: x
        
        @staticmethod
        def title(name):
            return lambda x: x
        
        @staticmethod
        def attach(body, name, attachment_type=None):
            pass
    
    allure = _AllureMock()

import pytest
from playwright.async_api import Page

from framework.pages.dashboard_page import DashboardPage
from framework.pages.login_page import LoginPage


@allure.epic("核心功能")
@allure.feature("仪表盘")
class TestDashboard:
    """仪表盘功能测试套件"""
    
    @pytest.fixture(autouse=True)
    async def setup(self, page: Page, test_user: dict[str, str]) -> None:
        """每个测试前的准备 - 完成登录"""
        self.page = page
        self.dashboard = DashboardPage(page)
        
        # 先登录
        login_page = LoginPage(page)
        await login_page.navigate()
        await login_page.login_with_credentials(
            email=test_user["email"],
            password=test_user["password"]
        )
        await self.dashboard.navigate()
    
    @allure.story("页面显示")
    @allure.title("仪表盘正常加载")
    @pytest.mark.smoke
    @pytest.mark.critical
    async def test_dashboard_loads(self) -> None:
        """
        测试步骤:
        1. 登录后访问仪表盘
        2. 验证页面正常加载
        """
        await self.dashboard.verify_dashboard_loaded()
    
    @allure.story("页面显示")
    @allure.title("显示欢迎消息")
    @pytest.mark.smoke
    async def test_welcome_message_displayed(self) -> None:
        """
        测试步骤:
        1. 打开仪表盘
        2. 验证欢迎消息显示
        """
        message = await self.dashboard.get_welcome_message()
        assert message, "欢迎消息应该不为空"
        assert "Welcome" in message or "欢迎" in message
    
    @allure.story("用户功能")
    @allure.title("用户已登录状态验证")
    @pytest.mark.smoke
    async def test_user_logged_in_state(self) -> None:
        """
        测试步骤:
        1. 打开仪表盘
        2. 验证用户登录状态（显示用户信息和退出按钮）
        """
        await self.dashboard.verify_user_logged_in()
    
    @allure.story("用户功能")
    @allure.title("退出登录功能")
    @pytest.mark.smoke
    @pytest.mark.critical
    async def test_logout_functionality(self) -> None:
        """
        测试步骤:
        1. 在仪表盘上点击退出按钮
        2. 验证返回登录页面
        """
        await self.dashboard.logout()
        
        # 验证返回登录页面
        assert "/login" in self.page.url
    
    @allure.story("访问权限")
    @allure.title("未登录用户无法访问仪表盘")
    @pytest.mark.critical
    async def test_unauthorized_access_denied(self, page: Page) -> None:
        """
        测试步骤:
        1. 创建新浏览器上下文（未登录）
        2. 直接访问仪表盘URL
        3. 验证被重定向到登录页面
        """
        new_page = await self.page.context.new_page()
        
        try:
            await new_page.goto(f"{self.dashboard.base_url}{self.dashboard.PATH}")
            
            # 应该被重定向到登录页面
            assert "/login" in new_page.url
        finally:
            await new_page.close()
