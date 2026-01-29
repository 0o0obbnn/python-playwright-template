"""Playwright测试框架 - 全局Pytest配置"""

from __future__ import annotations

import os
import sys
import platform
import time
from pathlib import Path
from typing import AsyncGenerator

import pytest
from playwright.async_api import async_playwright, Browser

from framework.config.settings import config
from framework.fixtures.data_fixtures import test_user
from framework.fixtures.visual_fixtures import configure_visual_regression, assert_visual
from framework.utils.logger import get_logger

logger = get_logger(__name__)


# ============================================================================
# 事件钩子
# ============================================================================

def pytest_configure(config: pytest.Config) -> None:
    """Pytest 启动前的配置"""
    logger.info("=" * 80)
    logger.info("Playwright + Pytest 测试框架启动")
    logger.info(f"测试环境: {os.getenv('ENVIRONMENT', 'test')}")
    logger.info(f"目标URL: {os.getenv('BASE_URL', 'https://test.example.com')}")
    logger.info(f"Python: {sys.version.split()[0]}")
    
    try:
        import importlib.metadata
        playwright_version = importlib.metadata.version("playwright")
    except:
        playwright_version = "unknown"
    
    logger.info(f"Playwright: {playwright_version}")
    logger.info(f"Platform: {platform.system()} {platform.release()}")
    logger.info("=" * 80)
    
    # 添加自定义元数据
    try:
        config.addinivalue_line("metadata", f"Platform: {platform.system()}")
        config.addinivalue_line("metadata", f"Python Version: {sys.version.split()[0]}")
        config.addinivalue_line("metadata", f"Playwright Version: {playwright_version}")
        config.addinivalue_line("metadata", f"Test Environment: {os.getenv('ENVIRONMENT', 'test')}")
        config.addinivalue_line("metadata", f"Target URL: {os.getenv('BASE_URL', 'N/A')}")
        config.addinivalue_line("metadata", f"CI Build: {os.getenv('CI_BUILD_ID', 'local')}")
    except:
        pass
    
    # 确保报告目录存在
    Path("reports/html").mkdir(parents=True, exist_ok=True)
    Path("reports/allure").mkdir(parents=True, exist_ok=True)
    Path("reports/screenshots").mkdir(parents=True, exist_ok=True)
    Path("reports/videos").mkdir(parents=True, exist_ok=True)
    Path("reports/traces").mkdir(parents=True, exist_ok=True)
    Path("htmlcov").mkdir(parents=True, exist_ok=True)


def pytest_unconfigure(config: pytest.Config) -> None:
    """Pytest 退出时的清理"""
    logger.info("=" * 80)
    logger.info("Playwright + Pytest 测试框架结束")
    logger.info("=" * 80)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """测试执行后的钩子 - 用于失败截图和状态记录"""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)
    
    if rep.failed:
        try:
            logger.warning(f"测试失败: {item.name}")
        except Exception as e:
            logger.error(f"处理失败钩子时出错: {e}")


def pytest_collection_modifyitems(session, config, items):
    """自定义测试排序规则"""
    priority_map = {
        "critical": 1,
        "smoke": 2,
        "regression": 3,
        "slow": 999,
    }
    
    def get_priority(item):
        """获取测试优先级"""
        for marker in item.iter_markers():
            if marker.name in priority_map:
                return priority_map[marker.name]
        return 500
    
    items.sort(key=get_priority)
    logger.info(f"测试排序完成，共 {len(items)} 个测试")


# ============================================================================
# 日志捕获 Fixture
# ============================================================================

@pytest.fixture(autouse=True)
def capture_logs(request):
    """自动捕获每个用例的日志并附加到 Allure 报告"""
    import allure
    from loguru import logger
    
    log_content = []
    
    def sink(message):
        log_content.append(message)
    
    handler_id = logger.add(sink, format="{time:HH:mm:ss} | {level: <8} | {message}", level="INFO")
    
    yield
    
    logger.remove(handler_id)
    
    if log_content:
        allure.attach(
            "".join(log_content),
            name="Test Execution Log",
            attachment_type=allure.attachment_type.TEXT,
        )


# ============================================================================
# 浏览器 Fixtures（支持并行）
# ============================================================================

@pytest.fixture(scope="session")
def worker_id():
    """获取当前 worker ID（用于并行测试隔离）"""
    return os.getenv("PYTEST_XDIST_WORKER", "gw0")


@pytest.fixture(scope="session")
def worker_report_dir(worker_id: str):
    """worker 隔离的报告目录"""
    report_base = Path("reports")
    worker_dir = report_base / worker_id
    worker_dir.mkdir(parents=True, exist_ok=True)
    (worker_dir / "html").mkdir(exist_ok=True)
    (worker_dir / "allure").mkdir(exist_ok=True)
    (worker_dir / "screenshots").mkdir(exist_ok=True)
    (worker_dir / "videos").mkdir(exist_ok=True)
    return worker_dir


@pytest.fixture(scope="session")
def browser_type_launch_args():
    """浏览器启动参数 - 优化反爬虫检测"""
    return {
        "headless": config.HEADLESS,
        "slow_mo": config.SLOW_MO,
        "args": [
            "--disable-blink-features=AutomationControlled",
            "--exclude-switches=enable-automation",
            "--disable-infobars",
            "--window-size=1920,1080",
            "--no-sandbox",
            "--disable-setuid-sandbox",
            "--disable-dev-shm-usage",
            "--disable-gpu",
            "--disable-web-security",
            "--ignore-certificate-errors",
            "--allow-running-insecure-content",
            "--disable-accelerated-2d-canvas",
            "--no-first-run",
            "--no-zygote",
        ],
        "proxy": {"server": config.HTTP_PROXY} if config.HTTP_PROXY else None,
    }


@pytest.fixture(scope="session")
async def browser(browser_type_launch_args):
    """创建浏览器实例（支持并行）"""
    logger.info(f"创建浏览器: {config.BROWSER_TYPE.value}")
    
    async with async_playwright() as p:
        browser_type = getattr(p, config.BROWSER_TYPE.value)
        browser = await browser_type.launch(**browser_type_launch_args)
        yield browser


@pytest.fixture
async def context(browser: Browser, worker_report_dir: Path, request: pytest.FixtureRequest):
    """创建浏览器上下文 - 集成 Trace Viewer 和反检测"""
    logger.info("创建浏览器上下文")
    
    video_dir = str(worker_report_dir / "videos") if config.VIDEO_ON_FAILURE else None
    user_agent = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
    
    ctx = await browser.new_context(
        viewport={"width": config.VIEWPORT_WIDTH, "height": config.VIEWPORT_HEIGHT},
        ignore_https_errors=config.IGNORE_HTTPS_ERRORS,
        record_video_dir=video_dir,
        user_agent=user_agent,
        locale="zh-CN",
        timezone_id="Asia/Shanghai",
    )
    
    # 注入反检测脚本
    await ctx.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
        if (!window.chrome) { window.chrome = {}; }
        window.chrome.runtime = {id: 'chrome-runtime-id'};
        const originalQuery = window.navigator.permissions.query;
        window.navigator.permissions.query = (parameters) => (
            parameters.name === 'notifications'
                ? Promise.resolve({state: Notification.permission})
                : originalQuery(parameters)
        );
        Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
        Object.defineProperty(navigator, 'languages', {get: () => ['zh-CN', 'zh', 'en-US', 'en']});
        delete navigator.__proto__.webdriver;
    """)
    
    if config.TRACE_ON_FAILURE:
        await ctx.tracing.start(screenshots=True, snapshots=True, sources=True)
    
    logger.info("浏览器上下文创建成功（已注入反检测脚本）")
    yield ctx
    
    # Teardown: 处理 Trace 保存
    if config.TRACE_ON_FAILURE:
        failed = (hasattr(request.node, "rep_call") and request.node.rep_call.failed) or \
                (hasattr(request.node, "rep_setup") and request.node.rep_setup.failed)
        
        if failed:
            trace_path = worker_report_dir / "traces" / f"{request.node.name}_{time.time()}.zip"
            trace_path.parent.mkdir(parents=True, exist_ok=True)
            await ctx.tracing.stop(path=str(trace_path))
            logger.warning(f"已保存 Trace: {trace_path}")
        else:
            await ctx.tracing.stop()
    
    await ctx.close()


@pytest.fixture
async def page(context: BrowserContext):
    """创建页面对象"""
    page = await context.new_page()
    page.set_default_timeout(config.DEFAULT_TIMEOUT)
    page.set_default_navigation_timeout(config.NAVIGATION_TIMEOUT)
    yield page
    await page.close()


# ============================================================================
# 测试数据 Fixtures
# ============================================================================

@pytest.fixture
def user_data():
    """获取测试用户数据"""
    return test_user()


@pytest.fixture
def test_data_dir() -> Path:
    """测试数据目录"""
    return Path(__file__).parent / "data"


@pytest.fixture
def screenshots_dir() -> Path:
    """截图目录"""
    return Path("reports/screenshots")


@pytest.fixture
def videos_dir() -> Path:
    """视频目录"""
    return Path("reports/videos")