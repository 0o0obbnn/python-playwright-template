"""
高质量测试示例 - 展示正确的元素定位方法

对比:
- ❌ 低质量定位器 (codegen生成的)
- ✅ 高质量定位器 (推荐使用)
"""

import pytest
from playwright.async_api import Page, expect
from framework.pages.base_page import BasePage


# ============================================================================
# 场景1: 登录表单
# ============================================================================

class LoginPage(BasePage):
    """登录页 - 使用正确的定位器"""

    # ✅ 方式1: 使用 data-testid (最稳定！)
    # 需要开发在HTML中添加: <input data-testid="username-input" />
    USERNAME_INPUT = "[data-testid='username-input']"
    PASSWORD_INPUT = "[data-testid='password-input']"
    LOGIN_BUTTON = "[data-testid='login-button']"

    # ✅ 方式2: 使用 ARIA 属性
    # 适用于已有可访问性属性的场景
    USERNAME_ARIA = "input[aria-label='用户名']"
    PASSWORD_ARIA = "input[aria-label='密码']"
    LOGIN_ARIA = "button[aria-label='登录']"

    # ✅ 方式3: 使用 Playwright 语义化定位器
    # 这些选择器更稳定且可读性好

    async def fill_username_testid(self, username: str):
        """使用 test-id 填写用户名"""
        await self.fill(self.USERNAME_INPUT, username)

    async def fill_username_label(self, username: str):
        """使用 label 填写用户名"""
        await self.page.get_by_label("用户名").fill(username)

    async def fill_username_placeholder(self, username: str):
        """使用 placeholder 填写用户名"""
        await self.page.get_by_placeholder("请输入用户名").fill(username)

    async def click_login_role(self):
        """使用 role 点击登录按钮"""
        await self.page.get_by_role("button", name="登录").click()

    async def click_login_text(self):
        """使用文本定位 (次优)"""
        await self.page.get_by_text("登录", exact=True).click()


@pytest.mark.asyncio
async def test_login_good(page: Page):
    """✅ 好的登录测试 - 使用稳定定位器"""
    login_page = LoginPage(page)

    await page.goto("/login")

    # 方式1: data-testid (推荐!)
    await login_page.fill_username_testid("testuser")
    await login_page.fill(login_page.PASSWORD_INPUT, "password")
    await login_page.click(login_page.LOGIN_BUTTON)

    # 方式2: 使用语义化定位器
    # await page.get_by_label("用户名").fill("testuser")
    # await page.get_by_label("密码", exact=True).fill("password")
    # await page.get_by_role("button", name="登录").click()


@pytest.mark.asyncio
async def test_login_bad(page: Page):
    """❌ 糟糕的登录测试 -codegen生成的代码"""
    await page.goto("/login")

    # ❌ 问题1: 使用 nth= 索引
    # await page.click(".input-group >> nth=0")

    # ❌ 问题2: 动态生成的ID
    # await page.fill("#input-field-auto-12345", "testuser")

    # ❌ 问题3: 纯样式类
    # await page.click(".mt-4.mb-3.btn-primary")

    # ❌ 问题4: 过深的嵌套
    # await page.click("div.container > div.row > div.col > form > button")


# ============================================================================
# 场景2: 表格操作
# ============================================================================

@pytest.mark.asyncio
async def test_table_operations_good(page: Page):
    """✅ 好的表格操作测试"""
    await page.goto("/users")

    # ✅ 使用 role 定位表格
    table = page.get_by_role("table")

    # ✅ 使用 text 定位行
    row = table.get_by_text("张三", exact=True)

    # ✅ 使用组合定位
    await row.get_by_role("button", name="编辑").click()
    await row.get_by_role("button", name="删除").click()


@pytest.mark.asyncio
async def test_table_operations_bad(page: Page):
    """❌ 糟糕的表格操作测试"""
    await page.goto("/users")

    # ❌ 使用索引定位行
    # await page.click("table tbody tr >> nth=2")

    # ❌ 使用深层嵌套
    # await page.click("div.table-wrapper div table tbody tr td button")


# ============================================================================
# 场景3: 模态框/弹窗
# ============================================================================

@pytest.mark.asyncio
async def test_modal_good(page: Page):
    """✅ 好的模态框测试"""
    # 打开模态框
    await page.get_by_role("button", name="新建用户").click()

    # 使用 test-id 定位模态框内的元素
    modal = page.locator("[data-testid='create-user-modal']")

    # 在模态框内查找元素 (作用域限定)
    await modal.get_by_label("用户名").fill("newuser")
    await modal.get_by_label("邮箱").fill("newuser@example.com")
    await modal.get_by_role("button", name="确认").click()


@pytest.mark.asyncio
async def test_modal_bad(page: Page):
    """❌ 糟糕的模态框测试"""
    # 打开模态框
    # await page.click(".btn-primary")  # 不明确

    # 定位模态框内容 (可能会定位到页面其他地方的同名元素)
    # await page.fill("#username", "newuser")  # 可能有多个 #username


# ============================================================================
# 场景4: 动态内容列表
# ============================================================================

@pytest.mark.asyncio
async def test_dynamic_list_good(page: Page):
    """✅ 好的动态列表测试"""
    await page.goto("/notifications")

    # ✅ 使用文本内容定位
    await page.get_by_text("系统消息", exact=True).click()

    # ✅ 使用 filter 精确匹配
    notification = page.get_by_role("listitem").filter(
        has_text="重要通知"
    )
    await notification.click()


# ============================================================================
# 场景5: 下拉选择
# ============================================================================

@pytest.mark.asyncio
async def test_select_good(page: Page):
    """✅ 好的下拉选择测试"""
    await page.goto("/settings")

    # ✅ 使用 label 定位
    select = page.get_by_label("语言设置")

    # ✅ 使用 select_option
    await select.select_option(label="中文（简体）")

    # 或使用 value
    # await select.select_option(value="zh-CN")


@pytest.mark.asyncio
async def test_select_bad(page: Page):
    """❌ 糟糕的下拉选择测试"""
    await page.goto("/settings")

    # ❌ 使用不稳定的类名
    # await page.select_option(".form-select >> nth=1", "zh-CN")


# ============================================================================
# 场景6: 文件上传
# ============================================================================

@pytest.mark.asyncio
async def test_file_upload_good(page: Page):
    """✅ 好的文件上传测试"""
    await page.goto("/upload")

    # ✅ 使用 test-id
    await page.set_input_files(
        "[data-testid='file-input']",
        "path/to/file.pdf"
    )


# ============================================================================
# 实用技巧
# ============================================================================

@pytest.mark.asyncio
async def test_useful_tips(page: Page):
    """有用的定位技巧"""

    await page.goto("/example")

    # 1. 使用 wait_for 等待元素
    await page.wait_for_selector(
        "[data-testid='loaded-content']",
        state="visible"
    )

    # 2. 使用 filter 组合条件
    submit_button = page.get_by_role("button").filter(
        has_text="提交"
    )
    await submit_button.click()

    # 3. 使用 has 定位父元素
    form = page.locator("form").filter(
        has=page.get_by_text("登录")
    )

    # 4. 使用 and/or 组合
    button = page.locator("button").filter(
        has_text="登录"
    ).and_(
        page.locator("[disabled]")
    )

    # 5. 使用 first/last (比 nth= 好)
    first_item = page.locator(".item").first
    last_item = page.locator(".item").last


# ============================================================================
# 页面对象模式最佳实践
# ============================================================================

class UserListPage(BasePage):
    """用户列表页 - 展示页面对象的最佳实践"""

    # 定义选择器常量
    USER_TABLE = "[data-testid='user-table']"
    ADD_USER_BUTTON = "[data-testid='add-user-button']"
    SEARCH_INPUT = "[data-testid='search-input']"

    def __init__(self, page):
        super().__init__(page)
        # 使用 SmartLocator 获取最佳定位器
        from framework.utils.locator_optimizer import SmartLocator
        self.smart = SmartLocator(page)

    async def search_user(self, name: str):
        """搜索用户"""
        await self.fill(self.SEARCH_INPUT, name)
        await self.page.keyboard.press("Enter")

    async def get_user_row(self, name: str):
        """获取用户行"""
        table = self.page.locator(self.USER_TABLE)
        return table.get_by_role("row").filter(
            has_text=name
        )

    async def edit_user(self, name: str):
        """编辑用户"""
        row = await self.get_user_row(name)
        await row.get_by_role("button", name="编辑").click()

    async def delete_user(self, name: str):
        """删除用户"""
        row = await self.get_user_row(name)
        await row.get_by_role("button", name="删除").click()


# ============================================================================
# 总结: 选择器优先级
# ============================================================================

"""
优先级排序（从高到低）:

1. data-testid ⭐⭐⭐⭐⭐
   - 最稳定，不受样式和文本变化影响
   - 需要开发团队配合添加

2. ARIA 属性 ⭐⭐⭐⭐
   - 提高可访问性
   - 语义清晰

3. Role + Name ⭐⭐⭐⭐
   - Playwright 推荐
   - 可读性好

4. Label/Placeholder ⭐⭐⭐
   - 对表单元素很有效

5. ID ⭐⭐
   - 需要确保ID是语义化的，不是动态生成的

6. Class ⭐
   - 仅在必要时使用
   - 避免使用纯样式类

避免使用:
❌ nth= 索引
❌ 动态ID
❌ 过深的嵌套
❌ 纯样式类
❌ XPath (除非必要)
"""
