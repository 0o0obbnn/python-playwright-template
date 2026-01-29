"""等待和重试辅助类"""

from __future__ import annotations

from typing import Callable, TypeVar, Any
import asyncio

from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

from framework.utils.logger import get_logger

logger = get_logger(__name__)

T = TypeVar("T")


class Wait:
    """等待辅助类 - 提供常用的等待方法"""
    
    @staticmethod
    async def wait_for_condition(
        condition: Callable[[], bool],
        timeout: int = 10,
        poll_interval: float = 0.5,
        message: str = "等待条件超时",
    ) -> None:
        """
        等待条件满足
        
        Args:
            condition: 返回布尔值的可调用对象
            timeout: 超时时间(秒)
            poll_interval: 轮询间隔(秒)
            message: 超时错误消息
        """
        elapsed = 0
        while elapsed < timeout:
            if condition():
                return
            await asyncio.sleep(poll_interval)
            elapsed += poll_interval
        
        raise TimeoutError(f"{message} (超时: {timeout}秒)")
    
    @staticmethod
    async def wait_for_value(
        getter: Callable[[], Any],
        expected: Any,
        timeout: int = 10,
        poll_interval: float = 0.5,
    ) -> Any:
        """等待值相等"""
        await Wait.wait_for_condition(
            lambda: getter() == expected,
            timeout=timeout,
            poll_interval=poll_interval,
            message=f"等待值 {expected} 超时",
        )
        return getter()
    
    @staticmethod
    async def wait_for_true(
        getter: Callable[[], bool],
        timeout: int = 10,
        poll_interval: float = 0.5,
    ) -> None:
        """等待条件为真"""
        await Wait.wait_for_condition(
            getter,
            timeout=timeout,
            poll_interval=poll_interval,
            message="等待为True超时",
        )
    
    @staticmethod
    async def wait_for_false(
        getter: Callable[[], bool],
        timeout: int = 10,
        poll_interval: float = 0.5,
    ) -> None:
        """等待条件为假"""
        await Wait.wait_for_condition(
            lambda: not getter(),
            timeout=timeout,
            poll_interval=poll_interval,
            message="等待为False超时",
        )


class Retry:
    """重试装饰器"""
    
    @staticmethod
    def with_retry(
        max_attempts: int = 3,
        delay: float = 1.0,
        backoff: float = 2.0,
    ):
        """
        创建重试装饰器
        
        Args:
            max_attempts: 最大尝试次数
            delay: 初始延迟(秒)
            backoff: 延迟倍增系数
        """
        def decorator(func: Callable) -> Callable:
            @retry(
                stop=stop_after_attempt(max_attempts),
                wait=wait_exponential(multiplier=delay, max=delay * (backoff ** max_attempts)),
                reraise=True,
            )
            async def async_wrapper(*args, **kwargs):
                logger.info(f"执行函数 {func.__name__}")
                return await func(*args, **kwargs)
            
            def sync_wrapper(*args, **kwargs):
                logger.info(f"执行函数 {func.__name__}")
                return func(*args, **kwargs)
            
            return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
        
        return decorator
