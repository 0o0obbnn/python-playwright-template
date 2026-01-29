"""验证码处理测试用例"""

import pytest
import allure
from playwright.async_api import Page

from framework.components.captcha_component import CaptchaComponent
from framework.pages.login_page import LoginPage


@allure.epic("验证码测试")
@allure.feature("图形验证码")
class TestImageCaptcha:
    """图形验证码测试"""

    @allure.story("登录验证码")
    @pytest.mark.critical
    async def test_login_with_captcha(self, page: Page):
        """
        测试登录时处理图形验证码

        步骤：
        1. 打开登录页面
        2. 输入用户名和密码
        3. 自动识别并输入验证码
        4. 提交登录
        5. 验证登录成功
        """
        # 初始化登录页
        login_page = LoginPage(page)
        await login_page.navigate()

        # 输入凭证
        await login_page.fill(LoginPage.EMAIL_INPUT, "test@example.com")
        await login_page.fill(LoginPage.PASSWORD_INPUT, "password123")

        # 处理验证码
        captcha = CaptchaComponent(page)
        success = await captcha.solve_image_captcha(
            image_selector="img.captcha-image",
            input_selector="input[name='captcha']",
            submit_selector=LoginPage.LOGIN_BUTTON,
        )

        assert success, "验证码识别失败"

        # 验证登录成功
        await login_page.wait_for_url("/dashboard")


@allure.feature("滑块验证")
class TestSliderCaptcha:
    """滑块验证测试"""

    @allure.story("登录滑块验证")
    @pytest.mark.critical
    async def test_login_with_slider(self, page: Page):
        """
        测试登录时处理滑块验证

        步骤：
        1. 打开登录页面
        2. 输入用户名和密码
        3. 自动完成滑块验证
        4. 验证登录成功
        """
        login_page = LoginPage(page)
        await login_page.navigate()

        # 输入凭证
        await login_page.fill(LoginPage.EMAIL_INPUT, "test@example.com")
        await login_page.fill(LoginPage.PASSWORD_INPUT, "password123")

        # 处理滑块验证
        captcha = CaptchaComponent(page)
        success = await captcha.solve_slider_captcha(
            slider_selector=".slider-handle",
            bg_selector=".captcha-bg",
            verify_selector=".success-message",
        )

        assert success, "滑块验证失败"

        # 验证登录成功
        await login_page.wait_for_url("/dashboard")


@allure.feature("自动验证码处理")
class TestAutoCaptcha:
    """自动验证码处理测试"""

    @allure.story("自动识别验证码类型")
    @pytest.mark.critical
    async def test_auto_solve_captcha(self, page: Page):
        """
        测试自动识别并处理验证码

        步骤：
        1. 打开登录页面
        2. 根据页面上的验证码类型自动选择处理方式
        3. 验证处理成功
        """
        login_page = LoginPage(page)
        await login_page.navigate()

        # 输入凭证
        await login_page.fill(LoginPage.EMAIL_INPUT, "test@example.com")
        await login_page.fill(LoginPage.PASSWORD_INPUT, "password123")

        # 自动处理验证码
        captcha = CaptchaComponent(page)

        # 图形验证码配置
        image_config = {
            "type": "image",
            "image_selector": "img.captcha-image",
            "input_selector": "input[name='captcha']",
            "submit_selector": LoginPage.LOGIN_BUTTON,
        }

        # 滑块验证码配置
        slider_config = {
            "type": "slider",
            "slider_selector": ".slider-handle",
            "bg_selector": ".captcha-bg",
            "verify_selector": ".success-message",
        }

        # 根据实际情况选择
        # 这里假设是图形验证码
        success = await captcha.auto_solve(image_config)

        assert success, "验证码处理失败"

        # 验证登录成功
        await login_page.wait_for_url("/dashboard")
