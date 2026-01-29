"""侧边栏组件"""

from __future__ import annotations

from typing import TYPE_CHECKING

import allure

from framework.utils.logger import get_logger

if TYPE_CHECKING:
    from playwright.async_api import Page

logger = get_logger(__name__)


class Sidebar:
    """侧边栏组件"""
    
    # 定位器
    ROOT = ".sidebar, nav, [role='navigation']"
    MENU_ITEMS = ".menu-item, li, [role='menuitem']"
    MENU_ITEM = ".menu-item, li, [role='menuitem']"
    
    def __init__(self, page: Page) -> None:
        self.page = page
    
    @allure.step("获取菜单项")
    async def get_menu_items(self) -> list[str]:
        """获取所有菜单项文本"""
        logger.info("获取菜单项")
        
        locators = await self.page.locator(self.MENU_ITEMS).all()
        return [text for text in [await loc.text_content() for loc in locators] if text is not None]
    
    @allure.step("点击菜单项: {item_name}")
    async def click_menu_item(self, item_name: str) -> None:
        """点击菜单项"""
        logger.info(f"点击菜单项: {item_name}")
        
        await self.page.click(f"{self.MENU_ITEM}:has-text('{item_name}')")
    
    @allure.step("检查菜单项是否可见: {item_name}")
    async def is_menu_item_visible(self, item_name: str) -> bool:
        """检查菜单项是否可见"""
        return await self.page.is_visible(f"{self.MENU_ITEM}:has-text('{item_name}')")
