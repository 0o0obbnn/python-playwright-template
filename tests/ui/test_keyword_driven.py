"""关键字驱动/数据驱动测试演示"""

import pytest
import allure
from playwright.async_api import Page

from framework.helpers.response_validator import ResponseValidator
from framework.utils.logger import get_logger
from framework.utils.data_loader import DataLoader
from framework.core.action_registry import ActionRegistry

logger = get_logger(__name__)


# ============================================================================
# 动作定义 (通常放在单独的 actions/ 目录下)
# ============================================================================

@ActionRegistry.register("login")
async def login_action(page: Page, data: dict) -> dict:
    """
    注册的登录动作
    """
    username = data.get("username")
    password = data.get("password")
    
    logger.info(f"执行注册动作 [login]: {username}")
    
    # 模拟 UI 操作 (实际项目中应调用 Page Objects)
    # await page.fill("#user", username) ...
    
    # 模拟返回实际结果
    if password == "password123":
        return {
            "url": "https://example.com/dashboard",
            "title": "Dashboard",
            "error_msg": None,
            "api_response": {"status": 200, "data": {"id": 1, "role": "admin"}}
        }
    else:
        return {
            "url": "https://example.com/login",
            "title": "Login",
            "error_msg": "Invalid credentials",
            "api_response": {"status": 401, "error": "Auth failed"}
        }


@allure.epic("框架高级特性")
@allure.feature("关键字驱动测试 (Keyword Driven)")
class TestKeywordDriven:

    @allure.story("通用业务流执行器 (Registry模式)")
    @allure.title("{case[title]}")
    @pytest.mark.parametrize("case", DataLoader.load_yaml("test_cases.yaml"))
    async def test_execute_case(self, page: Page, case: dict):
        """
        通用的测试执行入口 (重构版)
        1. 从 YAML 读取用例
        2. 使用 ActionRegistry 分发
        3. 智能验证
        """
        action_name = case["action"]
        data = case["data"]
        expected = case["expected"]
        
        with allure.step(f"执行动作: {action_name}"):
            # 核心变更：使用注册中心分发，消除了 if/else
            actual_result = await ActionRegistry.dispatch(action_name, page, data)
        
        with allure.step("验证结果"):
            ResponseValidator.validate(actual_result, expected)
