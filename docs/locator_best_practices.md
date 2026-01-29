"""
Playwright 元素定位最佳实践

优先级从高到低：
1. data-testid (最稳定)
2. aria 属性
3. Role + Name
4. Label 文本
5. Placeholder
6. CSS ID
7. CSS Class (避免使用)
"""

from playwright.async_api import Page, Locator

# ============================================================================
# 1. 最佳选择器：data-testid (推荐！)
# ============================================================================
# 在代码中添加: <button data-testid="submit-button">提交</button>
async def best_practice_test_id(page: Page):
    # ✅ 最佳方式 - 稳定，不会被样式或文本变化影响
    await page.click("[data-testid='submit-button']")
    await page.fill("[data-testid='username-input']", "testuser")


# ============================================================================
# 2. ARIA 属性
# ============================================================================
async def aria_selectors(page: Page):
    # ✅ ARIA 角色和名称很稳定
    await page.click("button[aria-label='提交']")
    await page.click("button[aria-label='Close dialog']")

    # 使用 get_by_role
    await page.get_by_role("button", name="提交").click()
    await page.get_by_role("textbox", name="用户名").fill("test")


# ============================================================================
# 3. Label 文本关联
# ============================================================================
async def label_selectors(page: Page):
    # ✅ 通过 label 文本定位（自动关联）
    await page.get_by_label("用户名").fill("test")
    await page.get_by_label("密码").fill("password")

    # 等价于
    await page.fill("input[label='用户名']", "test")


# ============================================================================
# 4. Placeholder
# ============================================================================
async def placeholder_selectors(page: Page):
    # ✅ 使用 placeholder
    await page.get_by_placeholder("请输入用户名").fill("test")


# ============================================================================
# 5. 文本内容 (慎用)
# ============================================================================
async def text_selectors(page: Page):
    # ⚠️ 文本选择器 - 只在必要时使用
    await page.get_by_text("登录").click()

    # ✅ 更好：使用 exact 模式
    await page.get_by_text("登录", exact=True).click()


# ============================================================================
# 6. CSS ID (相对稳定)
# ============================================================================
async def id_selectors(page: Page):
    # ✅ ID 选择器 - 如果ID是语义化的
    await page.click("#submit-button")
    await page.fill("#username", "test")

    # ❌ 避免：动态生成的ID
    # await page.click("#btn_12345_autogen")  # 会变化！


# ============================================================================
# 7. CSS Class (避免)
# ============================================================================
async def class_selectors(page: Page):
    # ❌ 避免：CSS类可能变化
    # await page.click(".btn-primary-large-md")

    # ✅ 如果必须用，使用组合选择器
    await page.click("button.submit-btn")


# ============================================================================
# 8. 使用过滤器组合
# ============================================================================
async def filter_combinations(page: Page):
    # ✅ 组合多个条件定位
    await page.get_by_role("button", name="登录").filter(
        has_text="登录"
    ).click()

    # 在特定元素内查找
    login_form = page.locator(".login-form")
    await login_form.get_by_role("button", name="登录").click()


# ============================================================================
# 9. 链式定位器 (Chain Locators)
# ============================================================================
async def chain_locators(page: Page):
    # ✅ 链式定位 - 从父元素到子元素
    await page.locator(".login-form").get_by_role("button", name="登录").click()

    # 或者
    page.locator("div").filter(has_text="用户名").locator("input").fill("test")


# ============================================================================
# 10. 使用相对定位 (Playwright 1.40+)
# ============================================================================
async def relative_locators(page: Page):
    # ✅ 相对定位
    submit_btn = page.get_by_role("button", name="登录")

    # 定位到提交按钮附近的元素
    cancel_btn = submit_btn.locator("xpath=following-sibling::button")


# ============================================================================
# ❌ 避免的选择器
# ============================================================================
async def bad_selectors(page: Page):
    # ❌ 糟糕：使用 nth= 索引
    # await page.click(".btn >> nth=0")  # 如果顺序变了就挂了

    # ❌ 糟糕：过深的嵌套
    # await page.click("div > div > div > div > button")

    # ❌ 糟糕：动态ID
    # await page.click("#auto-id-12345-btn")

    # ❌ 糟糕：依赖样式类
    # await page.click(".mt-4.p-4.bg-blue-500")


# ============================================================================
# 🛠️ 实用工具函数
# ============================================================================
async def get_stable_locator(page: Page, test_id: str) -> Locator:
    """获取稳定的 data-testid 定位器"""
    return page.locator(f"[data-testid='{test_id}']")


async def wait_and_click(page: Page, selector: str, timeout: int = 5000):
    """等待元素可见后点击"""
    locator = page.locator(selector)
    await locator.wait_for(state="visible", timeout=timeout)
    await locator.click()


async def safe_click(page: Page, selector: str, timeout: int = 5000):
    """安全点击 - 尝试多种策略"""
    try:
        # 策略1: 直接点击
        await page.click(selector, timeout=timeout)
    except:
        try:
            # 策略2: 滚动到元素后点击
            await page.locator(selector).scroll_into_view_if_needed()
            await page.click(selector, timeout=timeout)
        except:
            # 策略3: 使用 JS 点击
            await page.locator(selector).click(force=True)


# ============================================================================
# 📝 代码生成配置
# ============================================================================
"""
在项目中添加测试ID的最佳方式：

// React
<button data-testid="submit-button">提交</button>

// Vue
<button :data-testid="'submit-button'">提交</button>

// Angular
<button data-testid="submit-button">提交</button>

// HTML
<button data-testid="submit-button" type="submit">提交</button>

// 表单元素
<input data-testid="username-input" type="text" />
<input data-testid="password-input" type="password" />

// 链接
<a href="/dashboard" data-testid="dashboard-link">仪表盘</a>

// 图标
<button data-testid="close-button" aria-label="关闭">
  <IconX />
</button>
"""
