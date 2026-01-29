"""Mock Fixtures - 提供模拟数据和API拦截"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Callable, Any

from framework.utils.logger import get_logger

if TYPE_CHECKING:
    from playwright.async_api import Page, Route

logger = get_logger(__name__)


async def mock_api_response(
    page: Page,
    url_pattern: str,
    response_data: dict,
    status: int = 200,
) -> None:
    """模拟API响应"""
    async def handle_route(route: Route) -> None:
        if status >= 400:
            await route.abort()
        else:
            await route.fulfill(
                status=status,
                content_type="application/json",
                body=json.dumps(response_data),
            )
    
    await page.route(url_pattern, handle_route)
    logger.info(f"已模拟API: {url_pattern} -> {status}")


async def mock_api_list(
    page: Page,
    url_pattern: str,
    items: list[dict],
    status: int = 200,
) -> None:
    """模拟API列表响应"""
    response_data = {
        "code": 200 if status == 200 else status,
        "data": items,
        "message": "success" if status == 200 else "error",
    }
    await mock_api_response(page, url_pattern, response_data, status)


async def mock_login_api(
    page: Page,
    url_pattern: str = "**/api/auth/login",
    token: str = "fake_token_123",
) -> None:
    """模拟登录API"""
    response_data = {
        "code": 200,
        "data": {
            "token": token,
            "user": {
                "id": "user_123",
                "email": "test@example.com",
                "username": "test",
                "role": "user",
            },
        },
        "message": "Login successful",
    }
    await mock_api_response(page, url_pattern, response_data)


async def block_resource(page: Page, resource_type: str) -> None:
    """阻止特定类型的资源加载"""
    async def on_request(route: Route) -> None:
        if route.request.resource_type == resource_type:
            await route.abort()
        else:
            await route.continue_()
    
    await page.route("**/*", on_request)
    logger.info(f"已阻止资源类型: {resource_type}")
