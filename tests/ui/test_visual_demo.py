"""视觉回归测试示例"""

import pytest
import allure
from playwright.async_api import Page

from framework.fixtures.visual_fixtures import assert_visual
from framework.pages.login_page import LoginPage

@allure.feature("视觉回归测试")
class TestVisualRegression:

    @allure.story("登录页视觉一致性")
    @pytest.mark.skip(reason="CI环境或不同分辨率可能导致快照不匹配，仅在需要生成基准时运行")
    async def test_login_page_visual(self, page: Page, assert_visual):
        """
        测试登录页面的视觉一致性
        """
        login_page = LoginPage(page)
        await login_page.navigate()
        
        # 等待页面稳定
        await page.wait_for_load_state("networkidle")
        
        # 执行全页视觉断言
        await assert_visual(page, "login_page_full.png", full_page=True)
        
        # 针对特定元素（例如登录表单）
        # await assert_visual(page.locator("form"), "login_form.png")
