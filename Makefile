# Playwright + Pytest 测试框架 Makefile
# 提供常用命令的快捷方式

.PHONY: help install test test-smoke test-critical test-parallel test-headful test-rerun report clean lint format type-check

# 默认目标
.DEFAULT_GOAL := help

# 颜色定义
CYAN := \033[36m
GREEN := \033[32m
YELLOW := \033[33m
RED := \033[31m
RESET := \033[0m

help: ## 显示帮助信息
	@echo "$(CYAN)可用命令:$(RESET)"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(RESET) %s\n", $$1, $$2}'

# ============================================================================
# 安装和初始化
# ============================================================================

install: ## 安装所有依赖
	@echo "$(CYAN)安装项目依赖...$(RESET)"
	pip install pytest pytest-playwright playwright pytest-xdist pytest-rerunfailures pytest-html pytest-timeout pytest-assume pytest-metadata pytest-picked allure-pytest pytest-cov pytest-instafail pytest-ordering
	pip install pydantic pydantic-settings faker PyYAML python-dotenv requests loguru tenacity sqlalchemy asyncpg redis pillow httpx opencv-python
	pip install black mypy ruff pre-commit ipython
	@echo "$(GREEN)依赖安装完成!$(RESET)"

update: ## 更新依赖
	@echo "$(CYAN)更新依赖...$(RESET)"
	pip install --upgrade pytest pytest-playwright playwright pytest-xdist pytest-rerunfailures pytest-html pytest-timeout pytest-assume pytest-metadata pytest-picked allure-pytest pytest-cov pytest-instafail pytest-ordering
	@echo "$(GREEN)依赖更新完成!$(RESET)"

# ============================================================================
# 测试执行（优化版）
# ============================================================================

test: ## 运行所有测试
	@echo "$(CYAN)运行所有测试...$(RESET)"
	python -m pytest tests/ -v

test-quick: ## 快速测试（失败立即停止）
	@echo "$(CYAN)快速测试（失败即停）...$(RESET)"
	python -m pytest tests/ -v --instafail --timeout=60

test-coverage: ## 运行覆盖率测试
	@echo "$(CYAN)运行覆盖率测试...$(RESET)"
	python -m pytest tests/ \
		--cov=framework \
		--cov-report=html:htmlcov \
		--cov-report=term-missing \
		--cov-report=xml:coverage.xml \
		--cov-fail-under=80 \
		--cov-branch \
		-v
	@echo "$(GREEN)覆盖率报告已生成: htmlcov/index.html$(RESET)"

test-parallel: ## 并行运行测试（自动检测 CPU）
	@echo "$(CYAN)并行运行测试...$(RESET)"
	python -m pytest tests/ -n auto --dist loadscope -v

test-parallel-coverage: ## 并行测试 + 覆盖率
	@echo "$(CYAN)并行测试 + 覆盖率...$(RESET)"
	python -m pytest tests/ -n auto --dist loadscope \
		--cov=framework \
		--cov-append \
		--cov-report=html:htmlcov \
		--cov-report=term-missing \
		--cov-report=xml:coverage.xml \
		--cov-fail-under=80 \
		--cov-branch \
		-v

test-smoke: ## 运行冒烟测试
	@echo "$(CYAN)运行冒烟测试...$(RESET)"
	python -m pytest tests/ -m smoke -v

test-smoke-quick: ## 快速冒烟测试
	@echo "$(CYAN)快速冒烟测试...$(RESET)"
	python -m pytest tests/ -m smoke -v --instafail

test-critical: ## 运行核心功能测试
	@echo "$(CYAN)运行核心功能测试...$(RESET)"
	python -m pytest tests/ -m critical -v

test-regression: ## 运行回归测试
	@echo "$(CYAN)运行回归测试...$(RESET)"
	python -m pytest tests/ -m regression -v

test-ui: ## 运行UI测试
	@echo "$(CYAN)运行UI测试...$(RESET)"
	python -m pytest tests/ui/ -v

test-api: ## 运行API测试
	@echo "$(CYAN)运行API测试...$(RESET)"
	python -m pytest tests/api/ -v

test-e2e: ## 运行端到端测试
	@echo "$(CYAN)运行端到端测试...$(RESET)"
	python -m pytest tests/e2e/ -v

test-headful: ## 有头模式运行测试（显示浏览器）
	@echo "$(CYAN)有头模式运行测试...$(RESET)"
	python -m pytest tests/ --headed -v

test-rerun: ## 失败重试测试（重试2次）
	@echo "$(CYAN)失败重试测试...$(RESET)"
	python -m pytest tests/ --reruns 2 --reruns-delay 1 -v

test-debug: ## 调试模式运行测试
	@echo "$(CYAN)调试模式运行测试...$(RESET)"
	python -m pytest tests/ -v -s --headed --slowmo 1000

test-specific: ## 运行特定测试文件 (使用: make test-specific FILE=test_login.py)
	@echo "$(CYAN)运行测试: $(FILE)$(RESET)"
	python -m pytest tests/$(FILE) -v

test-keyword: ## 运行包含关键字的测试 (使用: make test-keyword KEYWORD=login)
	@echo "$(CYAN)运行包含关键字的测试: $(KEYWORD)$(RESET)"
	python -m pytest tests/ -k "$(KEYWORD)" -v

# ============================================================================
# 浏览器选择
# ============================================================================

test-chromium: ## 在Chromium上运行测试
	@echo"$(CYAN)在Chromium上运行测试...$(RESET)"
	python -m pytest tests/ --browser chromium -v

test-firefox: ## 在Firefox上运行测试
	@echo "$(CYAN)在Firefox上运行测试...$(RESET)"
	python -m pytest tests/ --browser firefox -v

test-webkit: ## 在WebKit上运行测试
	@echo "$(CYAN)在WebKit上运行测试...$(RESET)"
	python -m pytest tests/ --browser webkit -v

test-all-browsers: ## 在所有浏览器上运行测试
	@echo "$(CYAN)在所有浏览器上运行测试...$(RESET)"
	python -m pytest tests/ --browser chromium -v
	python -m pytest tests/ --browser firefox -v
	python -m pytest tests/ --browser webkit -v

# ============================================================================
# 报告生成
# ============================================================================

report: ## 生成Allure报告
	@echo "$(CYAN)生成Allure报告...$(RESET)"
	allure generate reports/allure -o reports/allure-report --clean
	@echo "$(GREEN)报告已生成: reports/allure-report/index.html$(RESET)"

report-serve: ## 启动Allure报告服务器
	@echo "$(CYAN)启动Allure报告服务器...$(RESET)"
	allure serve reports/allure

report-open: ## 打开HTML报告
	@echo "$(CYAN)打开HTML报告...$(RESET)"
	open reports/html/report.html || xdg-open reports/html/report.html

view-coverage: ## 查看覆盖率报告
	@echo "$(CYAN)打开覆盖率报告...$(RESET)"
	open htmlcov/index.html || xdg-open htmlcov/index.html

# ============================================================================
# 代码质量
# ============================================================================

lint: ## 运行代码检查
	@echo "$(CYAN)运行代码检查...$(RESET)"
	ruff check .
	@echo "$(GREEN)代码检查完成!$(RESET)"

lint-fix: ## 自动修复代码问题
	@echo "$(CYAN)自动修复代码问题...$(RESET)"
	ruff check --fix .
	@echo "$(GREEN)代码修复完成!$(RESET)"

format: ## 格式化代码
	@echo "$(CYAN)格式化代码...$(RESET)"
	black .
	@echo "$(GREEN)代码格式化完成!$(RESET)"

format-check: ## 检查代码格式
	@echo "$(CYAN)检查代码格式...$(RESET)"
	black --check .

type-check: ## 类型检查
	@echo "$(CYAN)运行类型检查...$(RESET)"
	mypy framework/ tests/
	@echo "$(GREEN)类型检查完成!$(RESET)"

qa: format lint type-check ## 运行所有质量检查
	@echo "$(GREEN)所有质量检查通过!$(RESET)"

# ============================================================================
# 清理
# ============================================================================

clean: ## 清理生成的文件
	@echo "$(CYAN)清理生成的文件...$(RESET)"
	rm -rf reports/html/*
	rm -rf reports/allure/*
	rm -rf reports/allure-report/*
	rm -rf reports/screenshots/*
	rm -rf reports/videos/*
	rm -rf reports/traces/*
	rm -rf htmlcov/*
	rm -rf coverage.xml
	rm -rf .pytest_cache
	rm -rf .ruff_cache
	rm -rf .mypy_cache
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	@echo "$(GREEN)清理完成!$(RESET)"

clean-logs: ## 清理日志文件
	@echo "$(CYAN)清理日志文件...$(RESET)"
	rm -rf reports/logs/*
	@echo "$(GREEN)日志清理完成!$(RESET)"

clean-all: clean clean-logs ## 清理所有生成文件
	@echo "$(GREEN)所有文件清理完成!$(RESET)"

# ============================================================================
# CI/CD相关
# ============================================================================

ci-test: ## CI 环境测试（并行 + 覆盖率 + 质量门禁）
	@echo "$(CYAN)CI 环境测试...$(RESET)"
	python -m pytest tests/ \
		-n auto \
		--dist loadscope \
		--browser chromium \
		--headless \
		--reruns 2 \
		--reruns-delay 1 \
		--timeout=300 \
		--cov=framework \
		--cov-append \
		--cov-report=xml:coverage.xml \
		--cov-report=term-missing \
		--cov-fail-under=80 \
		--tb=short \
		-v

ci-quick: ## CI 快速验证（失败即停）
	@echo "$(CYAN)CI 快速验证...$(RESET)"
	python -m pytest tests/ -m smoke -v --instafail

# ============================================================================
# 实用工具
# ============================================================================

shell: ## 进入Python Shell
	@echo "$(CYAN)进入Python Shell...$(RESET)"
	python

deps-tree: ## 显示依赖树
	@echo "$(CYAN)依赖树:$(RESET)"
	pip list

deps-outdated: ## 检查过期依赖
	@echo "$(CYAN)检查过期依赖...$(RESET)"
	pip list --outdated

init-project: install ## 初始化项目（首次使用）
	@echo "$(GREEN)项目初始化完成! 运行 'make test' 开始测试$(RESET)"

version: ## 显示版本信息
	@echo "$(CYAN)版本信息:$(RESET)"
	@echo "Python: $(shell python --version)"
	@echo "Pytest: $(shell python -m pytest --version)"
