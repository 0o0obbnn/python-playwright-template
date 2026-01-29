"""用户流程端到端测试"""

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


@allure.epic("端到端用户流程")
@allure.feature("完整用户工作流")
class TestUserFlow:
    """用户流程测试套件"""
    
    @allure.story("完整用户工作流")
    @allure.title("用户登录到仪表盘完整流程")
    @pytest.mark.smoke
    @pytest.mark.critical
    @pytest.mark.e2e
    async def test_complete_login_to_dashboard_flow(
        self,
        page: Page,
        test_user: dict[str, str]
    ) -> None:
        """
        端到端测试: 用户登录到访问仪表盘的完整流程
        
        测试步骤:
        1. 打开登录页面
        2. 输入有效凭证
        3. 点击登录按钮
        4. 验证跳转到仪表盘
        5. 验证仪表盘加载成功
        6. 验证用户信息显示正确
        """
        logger.info("开始端到端测试: 用户登录流程")
        
        # 第1步: 打开登录页面
        login_page = LoginPage(page)
        await login_page.navigate()
        
        # 第2-4步: 执行登录
        await login_page.login_with_credentials(
            email=test_user["email"],
            password=test_user["password"]
        )
        
        # 第5步: 验证仪表盘加载
        dashboard = DashboardPage(page)
        await dashboard.verify_dashboard_loaded()
        
        # 第6步: 验证用户信息
        await dashboard.verify_user_logged_in()
        
        # 获取欢迎消息
        message = await dashboard.get_welcome_message()
        logger.info(f"欢迎消息: {message}")
        
        allure.attach(
            f"最终URL: {page.url}\n欢迎消息: {message}",
            name="测试执行结果",
            attachment_type=allure.attachment_type.TEXT
        )
    
    @allure.story("完整用户工作流")
    @allure.title("用户登入登出完整流程")
    @pytest.mark.smoke
    @pytest.mark.e2e
    async def test_login_and_logout_flow(
        self,
        page: Page,
        test_user: dict[str, str]
    ) -> None:
        """
        端到端测试: 用户登入和登出的完整流程
        
        测试步骤:
        1. 用户登录
        2. 验证登录成功
        3. 执行退出登录
        4. 验证返回登录页面
        """
        logger.info("开始端到端测试: 登入登出流程")
        
        # 登录
        login_page = LoginPage(page)
        await login_page.navigate()
        await login_page.login_with_credentials(
            email=test_user["email"],
            password=test_user["password"]
        )
        
        # 验证登录成功
        dashboard = DashboardPage(page)
        await dashboard.verify_dashboard_loaded()
        
        # 退出登录
        await dashboard.logout()
        
        # 验证返回登录页面
        assert "/login" in page.url
        
        logger.info("登入登出流程测试完成")
    
    @allure.story("完整用户工作流")
    @allure.title("用户会话持久化测试")
    @pytest.mark.regression
    @pytest.mark.e2e
    async def test_user_session_persistence(
        self,
        page: Page,
        test_user: dict[str, str]
    ) -> None:
        """
        端到端测试: 验证用户会话持久化
        
        测试步骤:
        1. 用户登录
        2. 刷新页面
        3. 验证仍然保持登录状态
        4. 刷新多次，验证会话仍然有效
        """
        logger.info("开始端到端测试: 会话持久化")
        
        # 登录
        login_page = LoginPage(page)
        await login_page.navigate()
        await login_page.login_with_credentials(
            email=test_user["email"],
            password=test_user["password"]
        )
        
        # 等待登录完成
        dashboard = DashboardPage(page)
        await dashboard.verify_dashboard_loaded()
        
        # 刷新页面多次，验证会话持久
        for i in range(3):
            logger.info(f"刷新页面 #{i+1}")
            await page.reload()
            await dashboard.verify_user_logged_in()
        
        logger.info("会话持久化测试完成")
    
    @allure.story("完整用户工作流")
    @allure.title("错误恢复流程")
    @pytest.mark.regression
    @pytest.mark.e2e
    async def test_error_recovery_flow(
        self,
        page: Page,
        test_user: dict[str, str]
    ) -> None:
        """
        端到端测试: 从登录失败恢复到成功登录
        
        测试步骤:
        1. 尝试使用错误凭证登录
        2. 验证登录失败消息显示
        3. 修正凭证再次登录
        4. 验证最终登录成功
        """
        logger.info("开始端到端测试: 错误恢复流程")
        
        login_page = LoginPage(page)
        await login_page.navigate()
        
        # 第1-2步: 尝试错误登录
        await login_page.login_with_credentials(
            email=test_user["email"],
            password="wrongpassword"
        )
        
        # 验证登录失败
        error_message = await login_page.get_error_message()
        assert error_message, "应该显示错误消息"
        logger.info(f"登录失败消息: {error_message}")
        
        # 第3步: 再次导航到登录页面
        await login_page.navigate()
        
        # 第4步: 使用正确凭证登录
        await login_page.login_with_credentials(
            email=test_user["email"],
            password=test_user["password"]
        )
        
        # 验证登录成功
        dashboard = DashboardPage(page)
        await dashboard.verify_dashboard_loaded()
        
        logger.info("错误恢复流程测试完成")
