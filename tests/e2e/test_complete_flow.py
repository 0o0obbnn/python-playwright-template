"""端到端完整流程测试"""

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

from framework.pages.login_page import LoginPage
from framework.pages.dashboard_page import DashboardPage
from framework.utils.logger import get_logger

logger = get_logger(__name__)


@allure.epic("端到端测试")
@allure.feature("完整应用流程")
class TestCompleteFlow:
    """完整应用流程测试套件"""
    
    @allure.story("完整应用工作流")
    @allure.title("从登录到使用应用的完整流程")
    @pytest.mark.critical
    @pytest.mark.e2e
    async def test_complete_application_flow(
        self,
        page: Page,
        test_user: dict[str, str]
    ) -> None:
        """
        端到端测试: 完整应用工作流
        
        测试流程:
        1. 用户访问应用
        2. 进行身份验证（登录）
        3. 访问受保护的资源（仪表盘）
        4. 验证应用功能正常
        5. 退出应用
        """
        logger.info("=" * 80)
        logger.info("开始完整应用流程测试")
        logger.info("=" * 80)
        
        # 步骤1: 打开应用
        login_page = LoginPage(page)
        await login_page.navigate()
        logger.info("✓ 步骤1: 用户访问应用")
        
        # 步骤2: 用户登录
        await login_page.login_with_credentials(
            email=test_user["email"],
            password=test_user["password"]
        )
        logger.info("✓ 步骤2: 用户完成身份验证")
        
        # 步骤3: 验证进入仪表盘
        dashboard = DashboardPage(page)
        await dashboard.verify_dashboard_loaded()
        logger.info("✓ 步骤3: 用户访问受保护的资源")
        
        # 步骤4: 验证应用功能
        welcome_msg = await dashboard.get_welcome_message()
        assert welcome_msg, "应该显示欢迎消息"
        logger.info(f"✓ 步骤4: 应用功能正常 - 欢迎消息: {welcome_msg}")
        
        # 步骤5: 退出应用
        await dashboard.logout()
        assert "/login" in page.url
        logger.info("✓ 步骤5: 用户成功退出应用")
        
        logger.info("=" * 80)
        logger.info("完整应用流程测试通过！")
        logger.info("=" * 80)
