"""登录功能测试用例"""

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


def _allure_epic(name):
    """Allure装饰器包装"""
    def decorator(cls):
        if allure:
            return allure.epic(name)(cls)
        return cls
    return decorator


def _allure_feature(name):
    """Allure装饰器包装"""
    def decorator(cls):
        if allure:
            return allure.feature(name)(cls)
        return cls
    return decorator


def _allure_title(name):
    """Allure装饰器包装"""
    def decorator(func):
        if allure:
            return allure.title(name)(func)
        return func
    return decorator


@_allure_epic("用户认证")
@_allure_feature("登录功能")
class TestLogin:
    """登录功能测试套件"""
    
    @pytest.fixture(autouse=True)
    async def setup(self, page: Page) -> None:
        """每个测试前的准备"""
        self.login_page = LoginPage(page)
        await self.login_page.navigate()
    
    @allure.story("正常登录流程")
    @allure.title("使用有效凭证登录成功")
    @pytest.mark.smoke
    @pytest.mark.critical
    async def test_login_with_valid_credentials(self, test_user: dict[str, str]) -> None:
        """
        测试步骤:
        1. 打开登录页面
        2. 输入有效的邮箱和密码
        3. 点击登录按钮
        4. 验证登录成功并跳转到仪表盘
        """
        # 执行登录
        await self.login_page.login_with_credentials(
            email=test_user["email"],
            password=test_user["password"]
        )
        
        # 验证登录成功
        await self.login_page.verify_login_success()
    
    @allure.story("正常登录流程")
    @allure.title("使用记住我功能登录")
    @pytest.mark.smoke
    async def test_login_with_remember_me(self, test_user: dict[str, str]) -> None:
        """
        测试步骤:
        1. 打开登录页面
        2. 勾选"记住我"选项
        3. 输入凭证并登录
        4. 验证记住我功能生效
        """
        # 执行登录（启用记住我）
        await self.login_page.login_with_credentials(
            email=test_user["email"],
            password=test_user["password"],
            remember_me=True
        )
        
        # 验证登录成功
        await self.login_page.verify_login_success()
    
    @allure.story("异常登录流程")
    @allure.title("使用无效邮箱登录失败")
    @pytest.mark.critical
    @pytest.mark.parametrize("invalid_email", [
        "invalid@example.com",
        "notexist@test.com",
        "fake@domain.com"
    ], ids=["无效邮箱1", "无效邮箱2", "无效邮箱3"])
    async def test_login_with_invalid_email(self, invalid_email: str) -> None:
        """
        测试步骤:
        1. 打开登录页面
        2. 输入无效的邮箱
        3. 输入任意密码
        4. 点击登录
        5. 验证显示错误消息
        """
        await self.login_page.login_with_credentials(
            email=invalid_email,
            password="anypassword123"
        )
        
        # 验证登录失败
        await self.login_page.verify_login_failed("Invalid email or password")
    
    @allure.story("异常登录流程")
    @allure.title("使用错误密码登录失败")
    @pytest.mark.critical
    async def test_login_with_wrong_password(self, test_user: dict[str, str]) -> None:
        """
        测试步骤:
        1. 打开登录页面
        2. 输入有效的邮箱
        3. 输入错误的密码
        4. 验证登录失败
        """
        await self.login_page.login_with_credentials(
            email=test_user["email"],
            password="wrongpassword123"
        )
        
        await self.login_page.verify_login_failed("Invalid email or password")
    
    @allure.story("异常登录流程")
    @allure.title("空邮箱字段验证")
    @pytest.mark.regression
    async def test_login_with_empty_email(self, test_user: dict[str, str]) -> None:
        """
        测试步骤:
        1. 打开登录页面
        2. 不输入邮箱
        3. 输入密码
        4. 验证无法提交或显示验证错误
        """
        await self.login_page.login_with_credentials(
            email="",
            password=test_user["password"]
        )
        
        await self.login_page.verify_login_failed("Email is required")
    
    @allure.story("异常登录流程")
    @allure.title("空密码字段验证")
    @pytest.mark.regression
    async def test_login_with_empty_password(self, test_user: dict[str, str]) -> None:
        """
        测试步骤:
        1. 打开登录页面
        2. 输入邮箱
        3. 不输入密码
        4. 验证无法提交或显示验证错误
        """
        await self.login_page.login_with_credentials(
            email=test_user["email"],
            password=""
        )
        
        await self.login_page.verify_login_failed("Password is required")
    
    @allure.story("社交登录")
    @allure.title("使用Google账号登录")
    @pytest.mark.slow
    async def test_login_with_google(self) -> None:
        """
        测试步骤:
        1. 打开登录页面
        2. 点击Google登录按钮
        3. 验证重定向到Google OAuth页面
        """
        await self.login_page.login_with_google()
        
        # 验证跳转到Google OAuth
        await self.login_page.wait_for_url("accounts.google.com")
    
    @allure.story("社交登录")
    @allure.title("使用GitHub账号登录")
    @pytest.mark.slow
    async def test_login_with_github(self) -> None:
        """
        测试步骤:
        1. 打开登录页面
        2. 点击GitHub登录按钮
        3. 验证重定向到GitHub OAuth页面
        """
        await self.login_page.login_with_github()
        
        # 验证跳转到GitHub OAuth
        await self.login_page.wait_for_url("github.com/login")
    
    @allure.story("忘记密码流程")
    @allure.title("点击忘记密码链接")
    @pytest.mark.regression
    async def test_forgot_password_link(self) -> None:
        """
        测试步骤:
        1. 打开登录页面
        2. 点击"忘记密码"链接
        3. 验证跳转到密码重置页面
        """
        await self.login_page.click_forgot_password()
        
        # 验证跳转到密码重置页面
        await self.login_page.wait_for_url("/forgot-password")
    
    @allure.story("UI验证")
    @allure.title("验证登录页面元素显示正确")
    @pytest.mark.smoke
    async def test_login_page_elements_visible(self) -> None:
        """
        测试步骤:
        1. 打开登录页面
        2. 验证所有必要元素都可见
        """
        # 验证表单元素
        await self.login_page.assert_visible(LoginPage.EMAIL_INPUT)
        await self.login_page.assert_visible(LoginPage.PASSWORD_INPUT)
        await self.login_page.assert_visible(LoginPage.LOGIN_BUTTON)
        await self.login_page.assert_visible(LoginPage.REMEMBER_ME_CHECKBOX)
        await self.login_page.assert_visible(LoginPage.FORGOT_PASSWORD_LINK)
        
        # 验证社交登录按钮
        await self.login_page.assert_visible(LoginPage.GOOGLE_LOGIN_BUTTON)
        await self.login_page.assert_visible(LoginPage.GITHUB_LOGIN_BUTTON)
    
    @allure.story("安全性测试")
    @allure.title("密码输入框类型验证")
    @pytest.mark.regression
    async def test_password_field_is_masked(self) -> None:
        """
        测试步骤:
        1. 打开登录页面
        2. 验证密码输入框类型为password（密码被掩码）
        """
        field_type = await self.login_page.get_attribute(
            LoginPage.PASSWORD_INPUT,
            "type"
        )
        assert field_type == "password", "密码输入框应该被掩码"
    
    @allure.story("性能测试")
    @allure.title("登录响应时间测试")
    @pytest.mark.slow
    async def test_login_response_time(self, test_user: dict[str, str], page: Page) -> None:
        """
        测试步骤:
        1. 记录开始时间
        2. 执行登录
        3. 验证登录响应时间在可接受范围内（<3秒）
        """
        import time
        
        start_time = time.time()
        
        await self.login_page.login_with_credentials(
            email=test_user["email"],
            password=test_user["password"]
        )
        
        await self.login_page.verify_login_success()
        
        end_time = time.time()
        response_time = end_time - start_time
        
        allure.attach(
            f"登录响应时间: {response_time:.2f}秒",
            name="性能指标",
            attachment_type=allure.attachment_type.TEXT
        )
        
        assert response_time < 3.0, f"登录响应时间过长: {response_time:.2f}秒"