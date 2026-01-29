"""AML系统 - 风险评估功能测试"""

import os
import pytest
import allure
from playwright.async_api import Page

from framework.pages.aml_login_page import AMLLoginPage
from framework.pages.risk_assessment_page import RiskAssessmentPage

# 测试数据
RISK_ASSESSMENT_DATA = {
    "year": "2025",
    "beneficiary_owner": "中央国资",
    "state_holding": "直接控股",
    "net_asset_profit": "1111",
    "revenue_growth": "111",
    "customer_count": "111",
    "loan_total": "11111",
    "personal_loan_total": "11111",
    # 可以继续添加脚本中的其他字段...
    # 为了演示，只添加关键路径数据
    "regions": ["天津市", "河北省", "山西省", "内蒙古自治区"],
}


@allure.epic("AML反洗钱系统")
@allure.feature("风险评估模块")
class TestAMLRiskAssessment:
    """风险评估功能测试"""

    @allure.story("风险评估表单填报与保存")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.asyncio
    async def test_risk_assessment_fill_and_save(self, page: Page):
        """
        测试场景:
        1. 登录系统
        2. 进入风险评估模块
        3. 查询2025年记录
        4. 点击填报
        5. 填写表单（基础信息、财务数据、经营地域等）
        6. 保存草稿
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
        risk_page = RiskAssessmentPage(page)

        # 1. 登录
        with allure.step("前置条件: 用户登录"):
            await login_page.navigate()
            # 自动识别验证码，使用环境变量中的测试凭证
            await login_page.login(username, password)

        # 2. 导航
        await risk_page.navigate_to_module()

        # 3. 查询
        await risk_page.search_record(RISK_ASSESSMENT_DATA["year"])

        # 4. 开始填报
        await risk_page.start_fill_report()

        # 5. 填写表单
        with allure.step("填写风险评估表单"):
            # 基础信息
            await risk_page.select_in_row("受益所有人", RISK_ASSESSMENT_DATA["beneficiary_owner"])
            await risk_page.select_in_row("是否为国资直接控股", RISK_ASSESSMENT_DATA["state_holding"])
            
            # 财务信息
            await risk_page.fill_in_row("经营稳定性", RISK_ASSESSMENT_DATA["net_asset_profit"])
            # 注意: 脚本中可能有多个同名字段，这里仅示例
            # await risk_page.fill_in_row("年营业收入增长率", RISK_ASSESSMENT_DATA["revenue_growth"])
            
            # 贷款数据
            await risk_page.fill_in_row("贷款总额", RISK_ASSESSMENT_DATA["loan_total"])
            await risk_page.fill_in_row("个人贷总额", RISK_ASSESSMENT_DATA["personal_loan_total"])
            
            # 经营地域 (复杂操作)
            await risk_page.configure_regions(RISK_ASSESSMENT_DATA["regions"])

        # 6. 保存
        await risk_page.save_draft()
        
        # 验证 (可选)
        with allure.step("验证保存成功"):
            # 假设保存后会有提示或状态变化
            # await risk_page.assert_visible(".success-message")
            pass
