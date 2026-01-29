"""智能定位器 - 健壮性增强"""

import asyncio
from typing import List, Optional
from playwright.async_api import Page, Locator, TimeoutError as PlaywrightTimeoutError

from framework.utils.logger import get_logger

logger = get_logger(__name__)


class SmartLocator:
    """
    智能定位器辅助类
    实现"责任链模式"，当首选定位器失效时自动尝试备用定位器。
    """

    @staticmethod
    async def get(page: Page, selectors: List[str], timeout: int = 5000) -> Optional[Locator]:
        """
        尝试按顺序查找元素
        
        Args:
            page: Playwright Page 对象
            selectors: 定位器列表 (优先级从高到低)
            timeout: 每个定位器的尝试超时时间 (毫秒)
            
        Returns:
            找到的 Locator 对象，如果全部失败则返回 None (或抛出异常)
        """
        for i, selector in enumerate(selectors):
            try:
                # 尝试定位 (使用 fast timeout)
                logger.debug(f"尝试定位器 [{i+1}/{len(selectors)}]: {selector}")
                locator = page.locator(selector)
                
                # 验证可见性 (wait_for 隐含了存在性检查)
                await locator.first.wait_for(state="visible", timeout=timeout)
                
                if i > 0:
                    logger.warning(f"主定位器失效，已降级使用备用定位器: {selector}")
                
                return locator
            
            except PlaywrightTimeoutError:
                logger.debug(f"定位器超时: {selector}")
                continue
            except Exception as e:
                logger.error(f"定位器异常: {selector} - {e}")
                continue
        
        logger.error(f"所有定位器均失效: {selectors}")
        return None

    @staticmethod
    async def click_smart(page: Page, selectors: List[str], timeout: int = 5000) -> bool:
        """智能点击"""
        locator = await SmartLocator.get(page, selectors, timeout)
        if locator:
            await locator.first.click()
            return True
        raise ValueError(f"无法点击，元素未找到: {selectors}")

    @staticmethod
    async def fill_smart(page: Page, selectors: List[str], value: str, timeout: int = 5000) -> bool:
        """智能输入"""
        locator = await SmartLocator.get(page, selectors, timeout)
        if locator:
            await locator.first.fill(value)
            return True
        raise ValueError(f"无法输入，元素未找到: {selectors}")
