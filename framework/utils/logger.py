"""日志工具模块 - 基于loguru的统一日志管理"""

import re
import sys
from pathlib import Path
from typing import Any, Callable

from loguru import logger

from framework.config.settings import config


def create_sensitive_data_filter() -> Callable[[dict], bool]:
    """创建敏感信息过滤器
    
    过滤日志中的敏感信息，如密码、令牌、密钥等。
    
    Returns:
        过滤器函数
    """
    # 敏感信息匹配模式（正则表达式）
    sensitive_patterns = [
        # 匹配 password 字段
        r'password["\s]*[:=]["\s]*\S+',
        # 匹配 pwd 字段
        r'pwd["\s]*[:=]["\s]*\S+',
        # 匹配 token 字段
        r'token["\s]*[:=]["\s]*\S+',
        # 匹配 secret 字段
        r'secret["\s]*[:=]["\s]*\S+',
        # 匹配 api_key 字段
        r'api[_-]?key["\s]*[:=]["\s]*\S+',
        # 匹配 access_key 字段
        r'access[_-]?key["\s]*[:=]["\s]*\S+',
        # 匹配 private_key 字段
        r'private[_-]?key["\s]*[:=]["\s]*\S+',
        # 匹配 authorization 头
        r'authorization["\s]*[:=]["\s]*Bearer\s+\S+',
        # 匹配 Bearer token
        r'Bearer\s+\S+',
    ]
    
    def filter_func(record: dict) -> bool:
        """过滤敏感信息
        
        Args:
            record: 日志记录
            
        Returns:
            True（允许记录）
        """
        message = record["message"]
        
        # 对每条消息应用所有过滤规则
        for pattern in sensitive_patterns:
            message = re.sub(
                pattern,
                lambda m: m.group(0).split('=')[0].split(':')[0] + '=***REDACTED***',
                message,
                flags=re.IGNORECASE
            )
        
        # 更新消息内容
        record["message"] = message
        
        return True
    
    return filter_func


def setup_logger() -> None:
    """配置全局日志器"""
    # 确保日志目录存在
    if not config.LOG_DIR.exists():
        config.LOG_DIR.mkdir(parents=True, exist_ok=True)

    # 创建敏感信息过滤器
    sensitive_filter = create_sensitive_data_filter()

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
        filter=sensitive_filter,  # 应用敏感信息过滤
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
        diagnose=True,        # 诊断变量值
        filter=sensitive_filter,  # 应用敏感信息过滤
    )
    
    logger.info(f"日志系统初始化完成 [Level: {config.LOG_LEVEL}]")


def get_logger(name: str) -> Any:
    """获取指定名称的logger"""
    return logger.bind(name=name)


# 自动初始化
setup_logger()