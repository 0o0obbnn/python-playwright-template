"""AML系统登录功能测试"""

import os
import pytest
import allure
from playwright.async_api import Page, expect

from framework.pages.aml_login_page import AMLLoginPage


@allure.epic("AML反洗钱系统")
@allure.feature("登录模块")
class TestAMLLogin:
    """AML登录功能测试套件"""

    @allure.story("自动识别验证码并登录")
    @allure.title("使用有效凭证自动处理验证码登录成功")
    @pytest.mark.asyncio
    @pytest.mark.smoke
    async def test_aml_login_with_captcha_retry(self, page: Page):
        """
        测试步骤:
        1. 打开AML登录页面
        2. 输入账号和密码
        3. 自动识别图形验证码（包含识别失败/错误后的自动重试逻辑）
        4. 验证登录成功
        """
        # 验证环境变量已设置
        username = os.getenv("TEST_USERNAME", "")
        password = os.getenv("TEST_PASSWORD", "")

        if not username or not password:
            pytest.skip(
                "TEST_USERNAME or TEST_PASSWORD not set in environment. "
                "Please set these variables in .env file or environment."
            )

        login_page = AMLLoginPage(page)

        # 导航
        await login_page.navigate()

        # 执行登录 (内部会自动处理 OCR 识别和重试)
        # 使用环境变量中的测试凭证
        await login_page.login(
            username=username,
            password=password,
            max_retries=3
        )

        # 验证是否成功登录
        is_success = await login_page.verify_login_success()
        assert is_success, "AML系统登录失败"

    @allure.story("验证码手动刷新功能")
    @allure.title("点击验证码图片应刷新验证码")
    @pytest.mark.asyncio
    async def test_captcha_refresh(self, page: Page):
        """
        测试步骤:
        1. 打开登录页面
        2. 获取当前验证码图片的截图/属性
        3. 点击验证码图片
        4. 验证图片已变化
        """
        login_page = AMLLoginPage(page)
        await login_page.navigate()

        # 获取第一张图
        img = login_page.captcha_image_loc.first
        await expect(img).to_be_visible()
        src_before = await img.get_attribute("src")

        # 点击刷新
        await img.click()
        await page.wait_for_timeout(1000) # 等待请求完成

        # 获取第二张图
        src_after = await img.get_attribute("src")

        assert src_before != src_after, "点击验证码后图片未刷新"
