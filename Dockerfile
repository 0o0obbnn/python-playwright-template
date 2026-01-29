FROM mcr.microsoft.com/playwright/python:v1.40.0-jammy

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# 安装Poetry
RUN curl -sSL https://install.python-poetry.org | python3 - && \
    ln -s /root/.local/bin/poetry /usr/local/bin/poetry

# 复制项目文件
COPY pyproject.toml poetry.lock* ./

# 安装Python依赖
RUN poetry config virtualenvs.create false && \
    poetry install --no-dev

# 安装Playwright浏览器
RUN playwright install chromium firefox webkit && \
    playwright install-deps

# 复制测试文件
COPY . .

# 创建报告目录
RUN mkdir -p reports/{html,allure,screenshots,videos,traces,logs}

# 运行测试的命令
CMD ["pytest", "tests/", "-v", "--tb=short"]
