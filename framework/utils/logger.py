"""日志工具模块 - 基于loguru的统一日志管理"""

import sys
from pathlib import Path
from typing import Any

from loguru import logger

from framework.config.settings import config


def setup_logger() -> None:
    """配置全局日志器"""
    # 确保日志目录存在
    if not config.LOG_DIR.exists():
        config.LOG_DIR.mkdir(parents=True, exist_ok=True)

    # 移除默认的handler
    logger.remove()
    
    # 1. 控制台输出 (开发调试用)
    logger.add(
        sys.stdout,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{module}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=config.LOG_LEVEL,
        colorize=True,
    )
    
    # 2. 全量日志 (INFO及以上) - 用于还原现场
    # 文件名: logs/info.log (自动轮转)
    logger.add(
        str(config.LOG_DIR / "info.log"),
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} - {message}",
        level="INFO",
        rotation="10 MB",     # 每10MB切分文件
        retention="7 days",   # 保留7天
        compression="zip",
        encoding="utf-8",
        enqueue=True,         # 异步写入，避免阻塞测试
    )
    
    # 3. 错误日志 (ERROR及以上) - 用于快速定位报错
    # 文件名: logs/error.log
    logger.add(
        str(config.LOG_DIR / "error.log"),
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} - {message}",
        level="ERROR",
        rotation="10 MB",
        retention="30 days",
        encoding="utf-8",
        enqueue=True,
        backtrace=True,       # 记录异常堆栈
        diagnose=True         # 诊断变量值
    )
    
    logger.info(f"日志系统初始化完成 [Level: {config.LOG_LEVEL}]")


def get_logger(name: str) -> Any:
    """获取指定名称的logger"""
    return logger.bind(name=name)


# 自动初始化
setup_logger()