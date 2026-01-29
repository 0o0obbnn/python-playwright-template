<!-- OPENSPEC:START -->
# OpenSpec Instructions

These instructions are for AI assistants working in this project.

Always open `@/openspec/AGENTS.md` when the request:
- Mentions planning or proposals (words like proposal, spec, change, plan)
- Introduces new capabilities, breaking changes, architecture shifts, or big performance/security work
- Sounds ambiguous and you need the authoritative spec before coding

Use `@/openspec/AGENTS.md` to learn:
- How to create and apply change proposals
- Spec format and conventions
- Project structure and guidelines

Keep this managed block so 'openspec update' can refresh the instructions.

<!-- OPENSPEC:END -->

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an enterprise-grade Playwright + Pytest UI automation testing framework template (企业级 Playwright + Pytest UI自动化测试脚手架) that provides a complete testing infrastructure with best practices built-in. The project uses modern Python development tools and follows a comprehensive architecture pattern.

## Core Technologies

- **Playwright** (v1.40+): Browser automation with multi-browser support (Chromium, Firefox, WebKit)
- **Pytest** (v7.4+): Test framework with async support and rich plugin ecosystem
- **Poetry**: Modern Python dependency management and packaging
- **Allure**: Advanced test reporting with HTML reports and trend analysis
- **Pydantic v2**: Configuration management with type validation

## Common Development Commands

### Installation & Setup
```bash
# Install all dependencies (including Playwright browsers)
make install

# Install development dependencies with pre-commit hooks
make install-dev

# Initialize project (first time setup)
make init-project
```

### Running Tests
```bash
# Run all tests
make test

# Run smoke tests only
make test-smoke

# Run critical functionality tests
make test-critical

# Run tests in parallel (4 workers)
make test-parallel

# Run tests with visible browser (for debugging)
make test-headful

# Run tests with failure retry
make test-rerun

# Run specific test file
make test-specific FILE=test_login.py

# Run tests matching keyword
make test-keyword KEYWORD=login
```

### Browser-Specific Testing
```bash
# Test on specific browsers
make test-chromium
make test-firefox
make test-webkit
make test-all-browsers
```

### Test Categories
```bash
# UI tests only
make test-ui

# API tests only
make test-api

# End-to-end tests only
make test-e2e

# Regression tests
make test-regression
```

### Code Quality & Validation
```bash
# Run all quality checks (format + lint + type-check)
make qa

# Individual quality checks
make format          # Format code with Black
make format-check     # Check code formatting
make lint            # Run Ruff linter
make lint-fix        # Auto-fix linting issues
make type-check      # Run mypy type checking
```

### Reports & Analysis
```bash
# Generate Allure report
make report

# Start Allure report server
make report-serve

# Open HTML report directly
make report-open
```

### Docker Operations
```bash
# Build Docker image
make docker-build

# Run tests in Docker
make docker-test

# Start services (postgres + redis)
make docker-up

# Stop services
make docker-down
```

## Project Architecture

### Framework Structure (`framework/`)
The testing framework follows a layered architecture:

**Configuration Management**
- `framework/config/settings.py`: Global settings using Pydantic v2 with 100+ configurable options
- `framework/config/environments.py`: Environment-specific configuration overrides
- Environment variables loaded from `.env` file (copy from `.env.example`)

**Page Object Model**
- `framework/pages/base_page.py`: Base page class with 30+ common methods (navigation, interaction, waiting, assertions)
- `framework/pages/login_page.py`: Login page specific implementation
- `framework/pages/dashboard_page.py`: Dashboard page specific implementation
- All page objects inherit from `BasePage` and use Allure step decorators

**Reusable Components**
- `framework/components/`: UI component abstractions (header, sidebar, etc.)
- Components encapsulate common UI patterns for reuse across tests

**Test Utilities**
- `framework/utils/logger.py`: Structured logging with Loguru integration
- `framework/utils/data_generator.py`: Test data generation using Faker
- `framework/utils/api_client.py`: HTTP client with retry mechanisms
- `framework/utils/db_helper.py`: Database operations using SQLAlchemy

**Custom Fixtures**
- `framework/fixtures/browser_fixtures.py`: Browser and context creation with configuration
- `framework/fixtures/data_fixtures.py`: Test data fixtures and user management
- `framework/fixtures/mock_fixtures.py`: API mocking and service interception

**Test Helpers**
- `framework/helpers/assertions.py`: Custom assertion methods with detailed error messages
- `framework/helpers/waits.py`: Advanced waiting strategies and retry logic

### Test Organization (`tests/`)
Tests are organized by type and functionality:

**Pytest Configuration**
- `tests/conftest.py`: Global pytest setup with async event loop, browser fixtures, and hooks
- Configures automatic screenshots, video recording, and trace capture on failures
- Sets up test data directories and report generation

**Test Categories**
- `tests/ui/`: UI interaction tests (login, dashboard, user flows)
- `tests/api/`: API endpoint testing
- `tests/e2e/`: End-to-end workflow tests
- Tests use comprehensive marker system: `@pytest.mark.smoke`, `@pytest.mark.critical`, etc.

### Environment Configuration
The project uses comprehensive environment configuration:

**Key Configuration Areas**
- Browser settings (type, headless mode, viewport, timeouts)
- Test execution (parallel workers, retry strategies, failure capture)
- External services (database, Redis, API endpoints)
- Reporting (Allure, HTML, screenshots, videos, traces)
- CI/CD integration (GitHub Actions, notifications)

**Configuration Files**
- `pyproject.toml`: Poetry dependencies and tool configurations
- `pytest.ini`: Pytest settings and test markers
- `.env.example`: Environment variable template (copy to `.env`)

## Development Workflow

### Writing New Tests
1. Create Page Object in `framework/pages/` inheriting from `BasePage`
2. Use `@allure.step` decorators for test step documentation
3. Follow async/await patterns throughout
4. Use Pytest markers for categorization (`@pytest.mark.smoke`, `@pytest.mark.critical`)
5. Place tests in appropriate directory (`tests/ui/`, `tests/api/`, `tests/e2e/`)

### Test Data Management
- Use fixtures from `framework/fixtures/data_fixtures.py` for consistent test data
- Externalize test data in `data/` directory as JSON/YAML
- Use Faker for generating random test data via `framework/utils/data_generator.py`

### Running Tests in Different Modes
```bash
# Debug mode (slow motion, headed browser)
make test-debug

# CI mode (headless, parallel, optimized)
make ci-test

# Specific browser
pytest tests/ --browser firefox

# With custom timeout
pytest tests/ --timeout 60000
```

## Containerization & CI/CD

### Docker Support
- Multi-stage Dockerfile based on official Playwright Python image
- Docker Compose with PostgreSQL, Redis, and test services
- Health checks and service dependencies configured
- Volume mounting for code and cache optimization

### GitHub Actions
- Matrix testing across Python 3.11/3.12 and Chromium/Firefox/WebKit
- Parallel execution with dependency caching
- Comprehensive quality gates (lint, format, type-check)
- Automatic artifact collection and Allure report generation
- Coverage reporting and notification integration

## Key Features & Best Practices

### Advanced Test Capabilities
- Multi-browser support with consistent API
- Parallel test execution with configurable workers
- Intelligent retry mechanisms with exponential backoff
- Automatic failure capture (screenshots, videos, traces)
- Page Object Model with 30+ reusable methods
- Comprehensive assertion library with detailed error messages

### Enterprise-Grade Features
- Type safety throughout (mypy integration)
- Code quality enforcement (Black + Ruff)
- Structured logging with multiple levels
- Environment-specific configuration management
- Database and Redis integration
- API testing with retry logic
- Docker containerization for consistent environments

### Reporting & Monitoring
- Allure reports with step-by-step execution details
- HTML reports with screenshots and videos
- Coverage reporting with Codecov integration
- Slack and email notification support
- Sentry error tracking integration

## Important Notes for Claude Code

### Configuration Management
- Always modify `.env` file for local configuration (copy from `.env.example`)
- Environment-specific overrides are handled in `framework/config/environments.py`
- Browser settings and timeouts are centrally configurable

### Async Patterns
- All Playwright operations use async/await syntax
- Page objects and test methods must be async
- Use the provided browser/context/page fixtures from `tests/conftest.py`

### Error Handling
- Use BasePage assertion methods (`assert_visible`, `assert_text_contains`) for better error messages
- Leverage automatic retry mechanisms for flaky operations
- Check reports directory for screenshots/videos on test failures

### Performance Considerations
- Use parallel execution for large test suites: `make test-parallel`
- Consider browser selection for specific test requirements
- Monitor execution time and optimize timeout settings
- Use Docker for consistent test environments

### Integration Points
- API tests can reuse the same fixtures and utilities as UI tests
- Database operations available through `framework/utils/db_helper.py`
- External service mocking available in `framework/fixtures/mock_fixtures.py`
- CI/CD pipeline configured for multiple environments and strategies