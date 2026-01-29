"""AML登录功能测试 - 使用 Playwright 同步 API

import pytest
import allure
from playwright.sync_api import Page, expect

from framework.pages.aml_login_page import AMLLoginPage


@allure.epic("AML反洗钱系统")
@allure.feature("登录模块")
class TestAMLLoginSync:
    """AML登录功能测试套件 - 同步版本"""

    @allure.story("自动识别验证码并登录")
    @allure.title("使用有效凭证自动处理验证码登录成功")
    @pytest.mark.smoke
    def test_aml_login_with_captcha_retry_sync(self, page: Page):
        """
        测试步骤:
        1. 打开AML登录页面
        2. 输入账号和密码
        3. 自动识别图形验证码（包含识别失败/错误后的自动重试逻辑）
        4. 验证登录成功
        """
        login_page = AMLLoginPage(page)
        
        # 导航
        login_page.navigate_sync()  # 同步版本
        
        # 执行登录 (内部会自动处理 OCR 识别和重试)
        # 使用录制脚本中的真实凭证进行验证
        login_page.login_sync(
            username="111222333111222333",
            password="Abc12345678",
            max_retries=3
        )
        
        # 验证是否成功登录
        is_success = login_page.verify_login_success_sync()
        assert is_success, "AML系统登录失败"
