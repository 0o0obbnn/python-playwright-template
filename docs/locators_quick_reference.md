# Playwright 元素定位快速参考

## 🎯 问题：codegen 生成的选择器不准确

### ❌ 常见问题

```python
# 问题1: 使用不稳定的索引
await page.click(".btn-primary >> nth=0")

# 问题2: 动态生成的ID
await page.fill("#auto-gen-id-12345", "text")

# 问题3: 过深的嵌套
await page.click("div > div > div > button")

# 问题4: 纯样式类
await page.click(".mt-4.p-4.bg-blue-500")
```

---

## ✅ 解决方案

### 方案1: 添加 data-testid（最推荐！）⭐⭐⭐⭐⭐

**HTML端添加：**
```html
<button data-testid="submit-button">提交</button>
<input data-testid="username-input" placeholder="用户名" />
<a href="/dashboard" data-testid="dashboard-link">仪表盘</a>
```

**测试中使用：**
```python
# 非常稳定！
await page.click("[data-testid='submit-button']")
await page.fill("[data-testid='username-input']", "testuser")

# 或使用 get_by_test_id (Playwright 1.40+)
await page.get_by_test_id("submit-button").click()
```

---

### 方案2: 使用语义化定位器 ⭐⭐⭐⭐

```python
# ARIA 角色和名称
await page.get_by_role("button", name="登录").click()
await page.get_by_role("textbox", name="用户名").fill("test")
await page.get_by_role("link", name="仪表盘").click()

# Label 定位（表单）
await page.get_by_label("用户名").fill("testuser")

# Placeholder 定位
await page.get_by_placeholder("请输入用户名").fill("testuser")

# 文本定位
await page.get_by_text("登录", exact=True).click()

# Title 属性
await page.get_by_title("关闭").click()
```

---

### 方案3: 使用框架工具 ⭐⭐⭐⭐

```python
from framework.utils.locator_optimizer import SmartLocator

smart = SmartLocator(page)

# 自动选择最佳定位器
locator = await smart.get_by_test_id("submit-button")
await locator.click()

# 或根据元素信息智能选择
element_info = {
    'text': '提交',
    'role': 'button',
    'aria_label': '提交表单'
}
best = await smart.find_best_locator(element_info)
```

---

### 方案4: 组合定位器 ⭐⭐⭐

```python
# 在父元素内查找
form = page.locator("form.login-form")
await form.get_by_role("button", name="登录").click()

# 使用 filter
button = page.get_by_role("button").filter(has_text="登录")
await button.click()

# 使用 has
form = page.locator("form").filter(
    has=page.get_by_text("登录")
)
```

---

## 📋 选择器优先级

| 选择器 | 稳定性 | 推荐度 | 说明 |
|--------|--------|--------|------|
| `data-testid` | ⭐⭐⭐⭐⭐ | 最推荐 | 需要开发配合添加 |
| ARIA 属性 | ⭐⭐⭐⭐ | 推荐 | 语义化，可访问性好 |
| Role + Name | ⭐⭐⭐⭐ | 推荐 | Playwright 官方推荐 |
| Label/Placeholder | ⭐⭐⭐ | 可用 | 表单元素效果好 |
| 语义化 ID | ⭐⭐ | 慎用 | 避免动态ID |
| Class | ⭐ | 避免 | 样式类易变 |
| `nth=` 索引 | ❌ | 禁止 | 极不稳定 |

---

## 🔧 实用技巧

### 1. 等待策略

```python
# 等待元素可见
await page.wait_for_selector("[data-testid='content']", state="visible")

# 等待元素可点击
locator = page.get_by_role("button", name="提交")
await locator.wait_for(state="attached")

# 使用 wait_for
await page.wait_for_url("**/dashboard")
await page.wait_for_load_state("networkidle")
```

### 2. 链式操作

```python
# 先定位父元素，再定位子元素
container = page.locator(".user-list")
await container.get_by_role("button", name="编辑").click()
```

### 3. 滚动到元素

```python
locator = page.locator("[data-testid='submit-button']")
await locator.scroll_into_view_if_needed()
await locator.click()
```

### 4. 添加重试

```python
from tenacity import retry, stop_after_attempt

@retry(stop=stop_after_attempt(3))
async def click_with_retry(locator):
    await locator.click()
```

---

## 📝 页面对象模式示例

```python
from framework.pages.base_page import BasePage

class LoginPage(BasePage):
    """定义所有选择器为常量"""

    # 使用 data-testid
    USERNAME = "[data-testid='username-input']"
    PASSWORD = "[data-testid='password-input']"
    SUBMIT = "[data-testid='submit-button']"

    async def login(self, username, password):
        await self.goto("/login")
        await self.fill(self.USERNAME, username)
        await self.fill(self.PASSWORD, password)
        await self.click(self.SUBMIT)
        await self.page.wait_for_url("**/dashboard")
```

---

## 🎯 快速决策树

```
需要定位元素?
│
├─ 有 data-testid?
│  └─ ✅ 使用 [data-testid='xxx']
│
├─ 有 aria 属性?
│  └─ ✅ 使用 get_by_role() + name
│
├─ 是表单元素?
│  └─ ✅ 使用 get_by_label() 或 get_by_placeholder()
│
├─ 有明显文本?
│  └─ ✅ 使用 get_by_text(exact=True)
│
├─ 有语义化ID?
│  └─ ✅ 使用 #id
│
└─ 都没有?
   └─ ⚠️ 建议开发添加 data-testid
```

---

## 🚀 实战建议

### 给开发团队的建议

```html
<!-- 为交互元素添加 data-testid -->
<button data-testid="submit-button">提交</button>
<input data-testid="email-input" type="email" />
<a data-testid="home-link" href="/">首页</a>

<!-- 为表单添加 label -->
<label for="username">用户名</label>
<input id="username" name="username" />

<!-- 添加 ARIA 属性 -->
<button aria-label="关闭对话框">×</button>

<!-- 使用语义化 HTML -->
<nav aria-label="主导航">
  <a href="/home" data-testid="nav-home">首页</a>
</nav>
```

### 给测试团队的建议

1. **优先使用 data-testid** - 和开发沟通添加
2. **使用页面对象模式** - 集中管理选择器
3. **避免硬编码索引** - 使用语义化定位
4. **添加适当等待** - 处理动态内容
5. **使用框架工具** - SmartLocator 等辅助工具

---

## 📚 相关资源

- [Playwright 选择器最佳实践](https://playwright.dev/python/docs/selectors)
- [ARIA 规范](https://www.w3.org/WAI/ARIA/apg/)
- [本框架工具](framework/utils/locator_optimizer.py)
- [完整示例](tests/examples/test_locator_best_practices.py)
