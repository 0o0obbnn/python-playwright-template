"""浏览器Fixtures - 提供浏览器和上下文的创建和管理"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from framework.config.settings import config
from framework.config.environments import env_config
from framework.utils.logger import get_logger

if TYPE_CHECKING:
    from playwright.async_api import Browser, BrowserContext

logger = get_logger(__name__)


async def create_browser(playwright: Any) -> Browser:
    """创建浏览器实例"""
    logger.info(f"创建浏览器: {config.BROWSER_TYPE.value}")
    
    browser_type = getattr(playwright, config.BROWSER_TYPE.value)
    
    browser = await browser_type.launch(
        headless=config.HEADLESS,
        slow_mo=config.SLOW_MO,
        proxy={"server": config.HTTP_PROXY} if config.HTTP_PROXY else None,
    )
    
    logger.info(f"浏览器创建成功: {config.BROWSER_TYPE.value}")
    return browser


async def create_context(browser: Browser) -> BrowserContext:
    """创建浏览器上下文"""
    logger.info("创建浏览器上下文")
    
    context = await browser.new_context(
        viewport={
            "width": config.VIEWPORT_WIDTH,
            "height": config.VIEWPORT_HEIGHT,
        },
        ignore_https_errors=config.IGNORE_HTTPS_ERRORS,
        record_video_dir="reports/videos" if config.VIDEO_ON_FAILURE else None,
        record_har_path="reports/har" if config.TRACE_ON_FAILURE else None,
    )
    
    logger.info("浏览器上下文创建成功")
    return context
