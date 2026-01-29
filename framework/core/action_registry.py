"""关键字驱动 - 动作注册中心"""

from typing import Callable, Dict, Any, Awaitable
from framework.utils.logger import get_logger

logger = get_logger(__name__)

# 动作函数类型定义: 接收 Page 和 data (dict)，返回 dict
ActionFunc = Callable[..., Awaitable[Dict[str, Any]]]


class ActionRegistry:
    """
    动作注册中心
    
    用于解耦测试用例(YAML)与具体代码实现。
    使用 @ActionRegistry.register("login") 装饰器注册动作。
    """
    
    _actions: Dict[str, ActionFunc] = {}

    @classmethod
    def register(cls, name: str):
        """装饰器：注册一个动作"""
        def decorator(func: ActionFunc):
            if name in cls._actions:
                logger.warning(f"动作 '{name}' 被覆盖注册")
            cls._actions[name] = func
            return func
        return decorator

    @classmethod
    def get_action(cls, name: str) -> ActionFunc:
        """获取动作函数"""
        if name not in cls._actions:
            raise ValueError(f"未知的动作: {name}。请确保已使用 @ActionRegistry.register 注册。")
        return cls._actions[name]

    @classmethod
    async def dispatch(cls, name: str, page: Any, data: Dict[str, Any]) -> Dict[str, Any]:
        """分发执行动作"""
        func = cls.get_action(name)
        logger.info(f"Dispatching Action: {name}")
        return await func(page, data)
