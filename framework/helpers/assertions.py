"""自定义断言辅助类"""

from __future__ import annotations

from typing import Any

from framework.utils.logger import get_logger

logger = get_logger(__name__)


class Assert:
    """自定义断言类 - 提供增强的断言方法"""
    
    @staticmethod
    def equal(actual: Any, expected: Any, message: str = "") -> None:
        """断言相等"""
        assert actual == expected, message or f"期望 {expected}，实际 {actual}"
        logger.info(f"✓ 断言通过: {actual} == {expected}")
    
    @staticmethod
    def not_equal(actual: Any, expected: Any, message: str = "") -> None:
        """断言不相等"""
        assert actual != expected, message or f"期望不相等于 {expected}"
        logger.info(f"✓ 断言通过: {actual} != {expected}")
    
    @staticmethod
    def true(condition: bool, message: str = "") -> None:
        """断言为真"""
        assert condition, message or "条件应为True"
        logger.info("✓ 断言通过: 条件为True")
    
    @staticmethod
    def false(condition: bool, message: str = "") -> None:
        """断言为假"""
        assert not condition, message or "条件应为False"
        logger.info("✓ 断言通过: 条件为False")
    
    @staticmethod
    def is_none(value: Any, message: str = "") -> None:
        """断言为None"""
        assert value is None, message or f"期望None，实际 {value}"
        logger.info("✓ 断言通过: 值为None")
    
    @staticmethod
    def is_not_none(value: Any, message: str = "") -> None:
        """断言不为None"""
        assert value is not None, message or "值不应为None"
        logger.info("✓ 断言通过: 值不为None")
    
    @staticmethod
    def contains(container: Any, item: Any, message: str = "") -> None:
        """断言包含"""
        assert item in container, message or f"期望容器包含 {item}"
        logger.info(f"✓ 断言通过: 容器包含 {item}")
    
    @staticmethod
    def not_contains(container: Any, item: Any, message: str = "") -> None:
        """断言不包含"""
        assert item not in container, message or f"期望容器不包含 {item}"
        logger.info(f"✓ 断言通过: 容器不包含 {item}")
    
    @staticmethod
    def is_instance(obj: Any, cls: type, message: str = "") -> None:
        """断言实例类型"""
        assert isinstance(obj, cls), message or f"期望类型 {cls.__name__}，实际 {type(obj).__name__}"
        logger.info(f"✓ 断言通过: 对象类型为 {cls.__name__}")
    
    @staticmethod
    def starts_with(text: str, prefix: str, message: str = "") -> None:
        """断言字符串开头"""
        assert text.startswith(prefix), message or f"期望以 '{prefix}' 开头"
        logger.info(f"✓ 断言通过: 字符串以 '{prefix}' 开头")
    
    @staticmethod
    def ends_with(text: str, suffix: str, message: str = "") -> None:
        """断言字符串结尾"""
        assert text.endswith(suffix), message or f"期望以 '{suffix}' 结尾"
        logger.info(f"✓ 断言通过: 字符串以 '{suffix}' 结尾")
    
    @staticmethod
    def contains_string(text: str, substring: str, message: str = "") -> None:
        """断言包含子字符串"""
        assert substring in text, message or f"期望包含 '{substring}'"
        logger.info(f"✓ 断言通过: 文本包含 '{substring}'")
    
    @staticmethod
    def not_contains_string(text: str, substring: str, message: str = "") -> None:
        """断言不包含子字符串"""
        assert substring not in text, message or f"期望不包含 '{substring}'"
        logger.info(f"✓ 断言通过: 文本不包含 '{substring}'")
    
    @staticmethod
    def greater_than(actual: float, expected: float, message: str = "") -> None:
        """断言大于"""
        assert actual > expected, message or f"期望 {actual} > {expected}"
        logger.info(f"✓ 断言通过: {actual} > {expected}")
    
    @staticmethod
    def less_than(actual: float, expected: float, message: str = "") -> None:
        """断言小于"""
        assert actual < expected, message or f"期望 {actual} < {expected}"
        logger.info(f"✓ 断言通过: {actual} < {expected}")
    
    @staticmethod
    def greater_equal(actual: float, expected: float, message: str = "") -> None:
        """断言大于等于"""
        assert actual >= expected, message or f"期望 {actual} >= {expected}"
        logger.info(f"✓ 断言通过: {actual} >= {expected}")
    
    @staticmethod
    def less_equal(actual: float, expected: float, message: str = "") -> None:
        """断言小于等于"""
        assert actual <= expected, message or f"期望 {actual} <= {expected}"
        logger.info(f"✓ 断言通过: {actual} <= {expected}")
    
    @staticmethod
    def length_equal(container: Any, length: int, message: str = "") -> None:
        """断言长度相等"""
        assert len(container) == length, message or f"期望长度 {length}，实际 {len(container)}"
        logger.info(f"✓ 断言通过: 长度为 {length}")
    
    @staticmethod
    def is_empty(container: Any, message: str = "") -> None:
        """断言为空"""
        assert len(container) == 0, message or "期望容器为空"
        logger.info("✓ 断言通过: 容器为空")
    
    @staticmethod
    def is_not_empty(container: Any, message: str = "") -> None:
        """断言不为空"""
        assert len(container) > 0, message or "期望容器不为空"
        logger.info("✓ 断言通过: 容器不为空")
