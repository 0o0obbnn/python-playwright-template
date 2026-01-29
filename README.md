# 🎭 Playwright + Pytest UI自动化测试脚手架

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-1.40+-green.svg)](https://playwright.dev/)
[![Pytest](https://img.shields.io/badge/Pytest-7.4+-red.svg)](https://pytest.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

企业级 Playwright + Pytest UI自动化测试框架模板，提供完整的测试基础设施和最佳实践。

## ✨ 核心特性

### 🎯 测试能力
- ✅ **多浏览器支持**: Chromium, Firefox, WebKit
- ✅ **Page Object模式**: 高度可维护的页面对象设计
- ✅ **并行执行**: 使用 pytest-xdist 实现并行测试
- ✅ **失败重试**: 自动重试不稳定的测试
- ✅ **智能等待**: 内置智能等待和重试机制
- ✅ **截图和视频**: 失败时自动截图和录制视频
- ✅ **执行追踪**: Playwright Trace 完整记录测试执行

### 📊 报告和日志
- 📈 **Allure报告**: 美观的测试报告和趋势分析
- 📝 **HTML报告**: 自包含的HTML测试报告
- 📋 **结构化日志**: 基于 loguru 的彩色日志系统
- 🎬 **视频录制**: 保留失败测试的完整视频

### 🛠️ 开发体验
- 🔧 **类型安全**: 完整的类型提示和 mypy 检查
- 🎨 **代码质量**: Black 格式化 + Ruff Linting
- 📦 **依赖管理**: Poetry 现代化依赖管理
- 🐳 **Docker支持**: 容器化测试环境
- 🚀 **CI/CD就绪**: GitHub Actions 配置示例

## 📁 项目结构

```
playwright-test-scaffold/
├── framework/              # 测试框架核心
│   ├── config/            # 配置管理
│   │   ├── settings.py    # 全局配置（Pydantic）
│   │   └── environments.py
│   ├── pages/             # Page Objects
│   │   ├── base_page.py   # 页面基类
│   │   └── login_page.py  # 登录页面
│   ├── components/        # 可复用UI组件
│   ├── utils/            # 工具函数
│   │   ├── logger.py     # 日志工具
│   │   ├── data_generator.py
│   │   └── api_client.py
│   └── fixtures/         # 自定义fixtures
├── tests/                # 测试用例
│   ├── conftest.py      # Pytest配置
│   ├── ui/              # UI测试
│   ├── api/             # API测试
│   └── e2e/             # 端到端测试
├── data/                # 测试数据
├── reports/             # 测试报告输出
├── pyproject.toml       # 项目配置
├── pytest.ini           # Pytest配置
├── Makefile            # 命令快捷方式
└── README.md
```

## 🚀 快速开始

### 前置要求

- Python 3.11+
- Poetry (推荐) 或 pip
- Node.js (用于 Playwright)

### 1. 克隆项目

```bash
git clone <repository-url>
cd playwright-test-scaffold
```

### 2. 安装依赖

**使用 Make (推荐):**
```bash
make install
```

**使用 Poetry:**
```bash
poetry install
poetry run playwright install
```

**使用 pip:**
```bash
pip install -r requirements.txt
playwright install
```

### 3. 配置环境

复制环境变量模板并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```ini
# 环境配置
ENVIRONMENT=test
BASE_URL=https://test.example.com
API_BASE_URL=https://api.test.example.com

# 浏览器配置
BROWSER_TYPE=chromium
HEADLESS=true

# 测试用户
TEST_USER_EMAIL=test@example.com
TEST_USER_PASSWORD=your_password
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=your_admin_password

# 数据库配置（可选）
DB_HOST=localhost
DB_PORT=5432
DB_NAME=test_db
DB_USER=postgres
DB_PASSWORD=postgres
```

### 4. 运行测试

**运行所有测试:**
```bash
make test
```

**运行冒烟测试:**
```bash
make test-smoke
```

**并行运行测试:**
```bash
make test-parallel
```

**有头模式运行（显示浏览器）:**
```bash
make test-headful
```

## 📖 使用指南

### 编写测试用例

#### 1. 创建 Page Object

```python
# framework/pages/dashboard_page.py
from framework.pages.base_page import BasePage
from playwright.async_api import Page
import allure

class DashboardPage(BasePage):
    """仪表盘页面"""
    
    PATH = "/dashboard"
    
    # 定位器
    TITLE = "h1.dashboard-title"
    WELCOME_MESSAGE = ".welcome-message"
    
    def __init__(self, page: Page):
        super().__init__(page)
    
    @allure.step("打开仪表盘")
    async def navigate(self):
        await self.goto(self.PATH)
    
    @allure.step("获取欢迎消息")
    async def get_welcome_message(self) -> str:
        return await self.get_text(self.WELCOME_MESSAGE)
```

#### 2. 编写测试

```python
# tests/ui/test_dashboard.py
import pytest
import allure
from playwright.async_api import Page
from framework.pages.dashboard_page import DashboardPage

@allure.epic("核心功能")
@allure.feature("仪表盘")
class TestDashboard:
    
    @pytest.mark.smoke
    @pytest.mark.critical
    async def test_dashboard_loads(self, page: Page):
        """验证仪表盘正常加载"""
        dashboard = DashboardPage(page)
        await dashboard.navigate()
        await dashboard.assert_visible(DashboardPage.TITLE)
    
    @pytest.mark.regression
    async def test_welcome_message(self, page: Page):
        """验证欢迎消息显示"""
        dashboard = DashboardPage(page)
        await dashboard.navigate()
        message = await dashboard.get_welcome_message()
        assert "Welcome" in message
```

### 运行特定测试

**按标记运行:**
```bash
pytest -m smoke          # 冒烟测试
pytest -m critical       # 核心功能测试
pytest -m "smoke or critical"  # 多个标记
```

**按关键字运行:**
```bash
pytest -k login          # 运行包含"login"的测试
pytest -k "login and not google"  # 复杂过滤
```

**运行特定文件:**
```bash
pytest tests/ui/test_login.py
pytest tests/ui/test_login.py::TestLogin::test_valid_login
```

### 并行执行

```bash
# 使用4个worker并行执行
pytest -n 4

# 自动检测CPU核心数
pytest -n auto
```

### 失败重试

```bash
# 失败后重试2次，延迟1秒
pytest --reruns 2 --reruns-delay 1
```

## 📊 查看报告

### Allure 报告

```bash
# 生成报告
make report

# 启动报告服务器
make report-serve
```

访问 `http://localhost:端口` 查看报告。

### HTML 报告

测试运行后，在 `reports/html/report.html` 查看自包含的HTML报告。

```bash
# 打开HTML报告
make report-open
```

## 🎨 代码质量

### 格式化代码

```bash
make format          # 使用Black格式化
make format-check    # 检查格式
```

### 代码检查

```bash
make lint           # 运行Ruff检查
make lint-fix       # 自动修复问题
```

### 类型检查

```bash
make type-check     # 运行mypy类型检查
```

### 运行所有检查

```bash
make qa             # 运行所有质量检查
```

## 🐳 Docker 使用

### 构建镜像

```bash
make docker-build
```

### 运行测试

```bash
make docker-test
```

### 启动服务

```bash
make docker-up      # 启动所有服务
make docker-down    # 停止服务
```

## 🔧 高级配置

### 浏览器配置

在 `framework/config/settings.py` 中修改：

```python
# 浏览器类型
browser_type: BrowserType = BrowserType.CHROMIUM

# 视口大小
viewport_width: int = 1920
viewport_height: int = 1080

# 超时设置
default_timeout: int = 30000  # 30秒
```

### 自定义 Fixtures

在 `tests/conftest.py` 或 `framework/fixtures/` 中添加：

```python
@pytest.fixture
async def authenticated_page(page: Page, test_user: dict):
    """返回已登录的页面"""
    login_page = LoginPage(page)
    await login_page.navigate()
    await login_page.login_with_credentials(
        test_user["email"],
        test_user["password"]
    )
    return page
```

## 📝 最佳实践

### 1. Page Object 设计

- ✅ 每个页面一个类
- ✅ 定位器作为类常量
- ✅ 方法代表用户操作
- ✅ 使用 `@allure.step` 装饰器
- ✅ 继承 `BasePage` 复用通用方法

### 2. 测试组织

- ✅ 使用描述性的测试类和方法名
- ✅ 每个测试验证一个功能点
- ✅ 使用 Pytest 标记分类测试
- ✅ 添加清晰的文档字符串

### 3. 等待策略

- ✅ 使用智能等待而非固定sleep
- ✅ 利用 `expect()` 进行断言等待
- ✅ 合理设置超时时间
- ✅ 失败时提供清晰的错误信息

### 4. 数据管理

- ✅ 使用 fixtures 管理测试数据
- ✅ 将测试数据外部化（JSON/YAML）
- ✅ 使用 Faker 生成随机数据
- ✅ 环境特定配置分离

## 🤝 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [Playwright](https://playwright.dev/) - 强大的浏览器自动化
- [Pytest](https://pytest.org/) - 优秀的测试框架
- [Allure](https://docs.qameta.io/allure/) - 精美的测试报告

## 📞 支持

如有问题或建议，请：

- 提交 [Issue](../../issues)
- 查看 [Wiki](../../wiki)
- 联系维护者

## 🗺️ 路线图

- [ ] 添加 API 测试示例
- [ ] 集成性能测试
- [ ] 添加视觉回归测试
- [ ] 支持移动端测试
- [ ] 添加更多示例测试用例
- [ ] 完善 CI/CD 集成

---

**Happy Testing! 🎉**