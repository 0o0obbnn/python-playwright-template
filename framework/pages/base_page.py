"""Page Object模式基类 - 提供通用页面操作方法"""

from __future__ import annotations

from typing import Any, Literal

import allure
from playwright.async_api import ElementHandle, Locator, Page, expect
from tenacity import retry, stop_after_attempt, wait_fixed

from framework.config.settings import config
from framework.utils.logger import get_logger

logger = get_logger(__name__)


class BasePage:
    """页面对象基类 - 封装通用操作"""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.base_url = str(config.BASE_URL)
        self.timeout = config.DEFAULT_TIMEOUT

    # ========================================================================
    # 导航方法
    # ========================================================================

    @allure.step("打开页面: {url}")
    async def goto(
        self,
        url: str,
        wait_until: Literal[
            "load", "domcontentloaded", "networkidle", "commit"
        ] = "domcontentloaded",
    ) -> None:
        """
        导航到指定URL
        默认使用 domcontentloaded 以提高 SPA 应用的兼容性
        支持hash路由 (#/path) 和普通路由 (/path)
        """
        if url.startswith("http"):
            full_url = url
        elif url.startswith("#"):
            # 处理hash路由: 将hash路由附加到基础URL
            base_url_clean = str(self.base_url).rstrip("/")
            full_url = f"{base_url_clean}{url}"
        else:
            # 处理普通路由
            base = self.base_url.rstrip("/")
            path = url.lstrip("/")
            full_url = f"{base}/{path}"

        logger.info(f"导航到: {full_url}")
        try:
            logger.info("开始执行 page.goto()...")
            await self.page.goto(
                full_url,
                wait_until=wait_until,
                timeout=config.NAVIGATION_TIMEOUT,
            )
            logger.info("page.goto() 执行完成")
        except Exception as e:
            logger.error(f"导航失败: {full_url}, 错误信息: {e}")
            raise

    @allure.step("刷新页面")
    async def reload(self) -> None:
        """刷新当前页面"""
        logger.info("刷新页面")
        await self.page.reload(timeout=config.NAVIGATION_TIMEOUT)

    @allure.step("后退")
    async def go_back(self) -> None:
        """后退到上一页"""
        logger.info("后退到上一页")
        await self.page.go_back(timeout=config.NAVIGATION_TIMEOUT)

    @allure.step("前进")
    async def go_forward(self) -> None:
        """前进到下一页"""
        logger.info("前进到下一页")
        await self.page.go_forward(timeout=config.NAVIGATION_TIMEOUT)

    # ========================================================================
    # 元素定位和操作
    # ========================================================================

    def locator(self, selector: str | Locator) -> Locator:
        """获取元素定位器"""
        if isinstance(selector, str):
            return self.page.locator(selector)
        return selector

    @allure.step("点击元素: {selector}")
    async def click(
        self,
        selector: str | Locator,
        *,
        timeout: int | None = None,
        force: bool = False,
        button: Literal["left", "right", "middle"] = "left",
    ) -> None:
        """点击元素"""
        logger.info(f"点击元素: {selector}")
        if isinstance(selector, str):
            await self.page.click(
                selector, timeout=timeout or self.timeout, force=force, button=button
            )
        else:
            await selector.click(timeout=timeout or self.timeout, force=force, button=button)

    @allure.step("输入文本: {selector} -> {text}")
    async def fill(self, selector: str | Locator, text: str, *, timeout: int | None = None) -> None:
        """填充输入框"""
        logger.info(f"填充文本: {selector} = {text}")
        if isinstance(selector, str):
            await self.page.fill(selector, text, timeout=timeout or self.timeout)
        else:
            await selector.fill(text, timeout=timeout or self.timeout)

    @allure.step("逐字输入: {selector} -> {text}")
    async def type(
        self, selector: str | Locator, text: str, *, delay: int = 100, timeout: int | None = None
    ) -> None:
        """模拟打字输入"""
        logger.info(f"逐字输入: {selector} = {text}")
        if isinstance(selector, str):
            await self.page.type(selector, text, delay=delay, timeout=timeout or self.timeout)
        else:
            await selector.type(text, delay=delay, timeout=timeout or self.timeout)

    @allure.step("选择下拉选项: {selector} -> {value}")
    async def select_option(
        self,
        selector: str | Locator,
        value: str | list[str] | None = None,
        *,
        label: str | list[str] | None = None,
        index: int | list[int] | None = None,
        timeout: int | None = None,
    ) -> list[str]:
        """选择下拉选项"""
        logger.info(f"选择选项: {selector}")
        if isinstance(selector, str):
            return await self.page.select_option(
                selector, value=value, label=label, index=index, timeout=timeout or self.timeout
            )
        else:
            return await selector.select_option(
                value=value, label=label, index=index, timeout=timeout or self.timeout
            )

    @allure.step("勾选复选框: {selector}")
    async def check(self, selector: str | Locator, *, timeout: int | None = None) -> None:
        """勾选复选框或单选框"""
        logger.info(f"勾选: {selector}")
        if isinstance(selector, str):
            await self.page.check(selector, timeout=timeout or self.timeout)
        else:
            await selector.check(timeout=timeout or self.timeout)

    @allure.step("取消勾选: {selector}")
    async def uncheck(self, selector: str | Locator, *, timeout: int | None = None) -> None:
        """取消勾选"""
        logger.info(f"取消勾选: {selector}")
        if isinstance(selector, str):
            await self.page.uncheck(selector, timeout=timeout or self.timeout)
        else:
            await selector.uncheck(timeout=timeout or self.timeout)

    @allure.step("悬停在元素上: {selector}")
    async def hover(self, selector: str | Locator, *, timeout: int | None = None) -> None:
        """鼠标悬停"""
        logger.info(f"悬停: {selector}")
        if isinstance(selector, str):
            await self.page.hover(selector, timeout=timeout or self.timeout)
        else:
            await selector.hover(timeout=timeout or self.timeout)

    # ========================================================================
    # 等待方法
    # ========================================================================

    @allure.step("等待元素可见: {selector}")
    async def wait_for_selector(
        self,
        selector: str,
        *,
        state: Literal["attached", "detached", "visible", "hidden"] = "visible",
        timeout: int | None = None,
    ) -> ElementHandle | None:
        """等待元素出现"""
        logger.info(f"等待元素: {selector}, state={state}")
        return await self.page.wait_for_selector(
            selector, state=state, timeout=timeout or self.timeout
        )

    @allure.step("等待URL包含: {url_part}")
    async def wait_for_url(self, url_part: str, *, timeout: int | None = None) -> None:
        """等待URL匹配"""
        logger.info(f"等待URL包含: {url_part}")
        await self.page.wait_for_url(f"**/*{url_part}*", timeout=timeout or self.timeout)

    @allure.step("等待页面加载完成")
    async def wait_for_load_state(
        self,
        state: Literal["load", "domcontentloaded", "networkidle"] = "domcontentloaded",
        timeout: int | None = None,
    ) -> None:
        """等待页面加载状态 (对于SPA应用，建议使用 networkidle)"""
        logger.info(f"等待加载状态: {state}")
        await self.page.wait_for_load_state(state, timeout=timeout or self.timeout)

    @allure.step("等待SPA应用内容加载")
    async def wait_for_spa_content(
        self,
        timeout: int = 15000
    ) -> None:
        """等待SPA应用内容加载完成，特别适用于React/Vue/Angular应用"""
        logger.info("等待SPA应用内容加载...")

        # 等待网络活动静默
        await self.page.wait_for_load_state("networkidle", timeout=min(timeout, 10000))

        # 额外等待一段时间让JavaScript渲染完成
        await self.page.wait_for_timeout(min(timeout, 3000))

        logger.info("SPA应用内容加载完成")

    @retry(stop=stop_after_attempt(3), wait=wait_fixed(1))
    async def wait_for_element_stable(self, selector: str) -> None:
        """等待元素稳定（不再移动/变化）"""
        logger.info(f"等待元素稳定: {selector}")
        locator = self.page.locator(selector)
        await expect(locator).to_be_visible()
        await expect(locator).to_be_enabled()

    # ========================================================================
    # 信息获取方法
    # ========================================================================

    async def get_text(self, selector: str, *, timeout: int | None = None) -> str:
        """获取元素文本"""
        return await self.page.text_content(selector, timeout=timeout or self.timeout) or ""

    async def get_inner_text(self, selector: str, *, timeout: int | None = None) -> str:
        """获取元素内部文本"""
        return await self.page.inner_text(selector, timeout=timeout or self.timeout)

    async def get_attribute(
        self, selector: str, name: str, *, timeout: int | None = None
    ) -> str | None:
        """获取元素属性"""
        return await self.page.get_attribute(selector, name, timeout=timeout or self.timeout)

    async def get_value(self, selector: str, *, timeout: int | None = None) -> str:
        """获取输入框的值"""
        return await self.page.input_value(selector, timeout=timeout or self.timeout)

    async def is_visible(self, selector: str) -> bool:
        """检查元素是否可见"""
        return await self.page.is_visible(selector)

    async def is_enabled(self, selector: str) -> bool:
        """检查元素是否启用"""
        return await self.page.is_enabled(selector)

    async def is_checked(self, selector: str) -> bool:
        """检查元素是否被勾选"""
        return await self.page.is_checked(selector)

    @property
    def url(self) -> str:
        """当前页面URL"""
        return self.page.url

    @property
    async def title(self) -> str:
        """页面标题"""
        return await self.page.title()

    # ========================================================================
    # 断言增强方法
    # ========================================================================

    @allure.step("验证元素可见: {selector}")
    async def assert_visible(self, selector: str, *, timeout: int | None = None) -> None:
        """断言元素可见"""
        logger.info(f"验证元素可见: {selector}")
        await expect(self.page.locator(selector)).to_be_visible(timeout=timeout or self.timeout)

    @allure.step("验证元素不可见: {selector}")
    async def assert_hidden(self, selector: str, *, timeout: int | None = None) -> None:
        """断言元素隐藏"""
        logger.info(f"验证元素隐藏: {selector}")
        await expect(self.page.locator(selector)).to_be_hidden(timeout=timeout or self.timeout)

    @allure.step("验证元素文本: {selector} 包含 {expected_text}")
    async def assert_text_contains(
        self, selector: str, expected_text: str, *, timeout: int | None = None
    ) -> None:
        """断言元素包含文本"""
        logger.info(f"验证文本包含: {selector} 包含 {expected_text}")
        await expect(self.page.locator(selector)).to_contain_text(
            expected_text, timeout=timeout or self.timeout
        )

    @allure.step("验证URL包含: {expected_url}")
    async def assert_url_contains(self, expected_url: str, *, timeout: int | None = None) -> None:
        """断言URL包含指定文本"""
        logger.info(f"验证URL包含: {expected_url}")
        await expect(self.page).to_have_url(f"**/*{expected_url}*", timeout=timeout or self.timeout)

    # ========================================================================
    # 实用方法
    # ========================================================================

    @allure.step("截图: {name}")
    async def screenshot(self, name: str | None = None, full_page: bool = True) -> bytes:
        """截图"""
        screenshot_name = name or f"screenshot_{self.__class__.__name__}"
        logger.info(f"截图: {screenshot_name}")

        screenshot_bytes = await self.page.screenshot(full_page=full_page)
        allure.attach(
            screenshot_bytes, name=screenshot_name, attachment_type=allure.attachment_type.PNG
        )
        return screenshot_bytes

    async def execute_script(self, script: str, *args: Any) -> Any:
        """执行JavaScript"""
        logger.info(f"执行脚本: {script[:50]}...")
        return await self.page.evaluate(script, *args)

    async def scroll_to_element(self, selector: str) -> None:
        """滚动到元素"""
        logger.info(f"滚动到元素: {selector}")
        await self.page.locator(selector).scroll_into_view_if_needed()

    async def press_key(self, key: str) -> None:
        """按键"""
        logger.info(f"按键: {key}")
        await self.page.keyboard.press(key)

    async def upload_file(self, selector: str, file_path: str | list[str]) -> None:
        """上传文件"""
        logger.info(f"上传文件: {selector} -> {file_path}")
        await self.page.set_input_files(selector, file_path)

    async def accept_dialog(self) -> None:
        """接受对话框"""
        self.page.once("dialog", lambda dialog: dialog.accept())

    async def dismiss_dialog(self) -> None:
        """取消对话框"""
        self.page.once("dialog", lambda dialog: dialog.dismiss())
