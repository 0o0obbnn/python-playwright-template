"""登录页面 Page Object"""

import allure
from playwright.async_api import Page

from framework.pages.base_page import BasePage
from framework.utils.logger import get_logger

logger = get_logger(__name__)


class LoginPage(BasePage):
    """登录页面对象"""
    
    # 页面路径
    PATH = "#/login"
    
    # 定位器
    EMAIL_INPUT = 'input[name="email"]'
    PASSWORD_INPUT = 'input[name="password"]'
    LOGIN_BUTTON = 'button[type="submit"]'
    REMEMBER_ME_CHECKBOX = 'input[name="remember"]'
    FORGOT_PASSWORD_LINK = 'a[href="/forgot-password"]'
    ERROR_MESSAGE = '.error-message'
    SUCCESS_MESSAGE = '.success-message'
    
    # 社交登录
    GOOGLE_LOGIN_BUTTON = 'button[data-provider="google"]'
    GITHUB_LOGIN_BUTTON = 'button[data-provider="github"]'
    
    def __init__(self, page: Page) -> None:
        super().__init__(page)
    
    @allure.step("打开登录页面")
    async def navigate(self) -> None:
        """导航到登录页面"""
        # 对于hash路由，我们需要先导航到基础URL，然后设置hash
        if self.PATH.startswith('#'):
            # 分离基础路径和hash部分
            base_url_without_path = str(self.base_url).split('#')[0].split('?')[0]
            if base_url_without_path.endswith('/'):
                base_url_without_path = base_url_without_path[:-1]
            hash_path = self.PATH
            full_url = f"{base_url_without_path}{hash_path}"
        else:
            full_url = self.PATH

        await self.goto(full_url)
        # 对于SPA应用，等待网络空闲以确保所有资源加载完成
        await self.wait_for_load_state("networkidle")
        # 等待登录表单容器出现
        await self.wait_for_selector('.login-form', timeout=10000)
        logger.info("登录页面已加载")
    
    @allure.step("使用邮箱密码登录: {email}")
    async def login_with_credentials(
        self,
        email: str,
        password: str,
        *,
        remember_me: bool = False
    ) -> None:
        """使用邮箱密码登录"""
        logger.info(f"尝试登录: {email}")
        
        # 填写邮箱
        await self.fill(self.EMAIL_INPUT, email)
        
        # 填写密码
        await self.fill(self.PASSWORD_INPUT, password)
        
        # 记住我
        if remember_me:
            await self.check(self.REMEMBER_ME_CHECKBOX)
        
        # 点击登录按钮
        await self.click(self.LOGIN_BUTTON)
        
        # 等待导航完成
        await self.wait_for_load_state()
        
        logger.info("登录请求已提交")
    
    @allure.step("使用Google账号登录")
    async def login_with_google(self) -> None:
        """使用Google账号登录"""
        logger.info("点击Google登录")
        await self.click(self.GOOGLE_LOGIN_BUTTON)
    
    @allure.step("使用GitHub账号登录")
    async def login_with_github(self) -> None:
        """使用GitHub账号登录"""
        logger.info("点击GitHub登录")
        await self.click(self.GITHUB_LOGIN_BUTTON)
    
    @allure.step("点击忘记密码")
    async def click_forgot_password(self) -> None:
        """点击忘记密码链接"""
        logger.info("点击忘记密码")
        await self.click(self.FORGOT_PASSWORD_LINK)
    
    @allure.step("验证登录成功")
    async def verify_login_success(self) -> None:
        """验证登录成功"""
        # 方式1: 检查URL变化
        await self.wait_for_url("/dashboard")
        
        # 方式2: 检查成功消息
        await self.assert_visible(self.SUCCESS_MESSAGE)
        
        logger.info("登录成功验证通过")
    
    @allure.step("验证登录失败")
    async def verify_login_failed(self, expected_error: str | None = None) -> None:
        """验证登录失败"""
        await self.assert_visible(self.ERROR_MESSAGE)
        
        if expected_error:
            await self.assert_text_contains(self.ERROR_MESSAGE, expected_error)
        
        logger.info("登录失败验证通过")
    
    async def get_error_message(self) -> str:
        """获取错误消息"""
        return await self.get_text(self.ERROR_MESSAGE)
    
    async def is_remember_me_checked(self) -> bool:
        """检查"记住我"是否勾选"""
        return await self.is_checked(self.REMEMBER_ME_CHECKBOX)