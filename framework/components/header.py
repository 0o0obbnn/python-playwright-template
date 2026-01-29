"""组件基类 - 页面组件的基础类"""

from __future__ import annotations

from typing import TYPE_CHECKING

import allure

from framework.utils.logger import get_logger

if TYPE_CHECKING:
    from playwright.async_api import Locator, Page

logger = get_logger(__name__)


class BaseComponent:
    """UI组件基类"""
    
    def __init__(self, page: Page, root_selector: str) -> None:
        """
        初始化组件
        
        Args:
            page: Playwright Page对象
            root_selector: 组件根元素选择器
        """
        self.page = page
        self.root_selector = root_selector
        self.root_locator = page.locator(root_selector)
    
    def locator(self, selector: str) -> Locator:
        """获取组件内相对定位器"""
        return self.root_locator.locator(selector)
    
    @allure.step("等待组件出现")
    async def wait_for_visible(self, timeout: int = 30000) -> None:
        """等待组件可见"""
        logger.info(f"等待组件可见: {self.root_selector}")
        await self.root_locator.first.wait_for(state="visible", timeout=timeout)
    
    async def is_visible(self) -> bool:
        """检查组件是否可见"""
        return await self.root_locator.first.is_visible()
    
    async def is_hidden(self) -> bool:
        """检查组件是否隐藏"""
        return not await self.is_visible()
