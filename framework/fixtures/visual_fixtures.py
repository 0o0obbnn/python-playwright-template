"""视觉回归测试 Fixtures"""

import pytest
from playwright.async_api import expect, Page, Locator
from typing import Union, Optional

from framework.config.settings import config
from framework.utils.logger import get_logger

logger = get_logger(__name__)


@pytest.fixture(scope="session", autouse=True)
def configure_visual_regression():
    """
    全局配置视觉回归测试默认参数
    
    注意: Playwright Python 目前没有全局 expect.configure，
    这里主要用于确保目录存在。
    """
    if not config.VISUAL_SNAPSHOT_DIR.exists():
        config.VISUAL_SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"视觉测试配置: Threshold={config.VISUAL_THRESHOLD}, Dir={config.VISUAL_SNAPSHOT_DIR}")


@pytest.fixture
def assert_visual(page: Page):
    """
    视觉回归断言 Fixture
    
    使用方法:
    await assert_visual(page, "homepage.png")
    await assert_visual(element, "button.png", threshold=0.1)
    """
    
    async def _visual_check(
        target: Union[Page, Locator], 
        name: str, 
        threshold: float = config.VISUAL_THRESHOLD,
        full_page: bool = False,
        **kwargs
    ):
        """
        执行视觉快照比对
        
        Args:
            target: Page 或 Locator 对象
            name: 快照名称 (会自动添加 .png)
            threshold: 差异阈值 (0.0 - 1.0)
            full_page: 是否全页截图 (仅当 target 为 Page 时有效)
            **kwargs: 传递给 to_have_screenshot 的其他参数
        """
        if not name.endswith(".png"):
            name += ".png"
            
        logger.info(f"执行视觉断言: {name} (threshold={threshold})")
        
        try:
            # 构建参数
            params = {
                "name": name,
                "threshold": threshold,
            }
            
            # 如果是 Page 对象且需要全页
            if isinstance(target, Page) and full_page:
                params["full_page"] = True
                
            # 合并其他参数
            params.update(kwargs)
            
            # 执行断言
            await expect(target).to_have_screenshot(**params)
            
        except AssertionError as e:
            logger.error(f"视觉断言失败 [{name}]: {e}")
            if config.VISUAL_UPDATE_SNAPSHOTS:
                logger.warning("已启用快照更新模式，但这通常通过 CLI 参数 --update-snapshots 控制")
            raise e

    return _visual_check
