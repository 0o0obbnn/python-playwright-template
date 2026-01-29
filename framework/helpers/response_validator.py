"""响应验证器 - 支持复杂对象的智能匹配"""

from typing import Any, Dict, List, Union
import re
from framework.utils.logger import get_logger

logger = get_logger(__name__)

class ResponseValidator:
    """
    智能响应验证器
    支持部分匹配、正则匹配、类型检查
    """

    @staticmethod
    def validate(actual: Any, expected: Any, path: str = "root") -> None:
        """
        验证实际结果是否符合预期
        
        Args:
            actual: 实际结果
            expected: 预期结果 (支持值、正则表达式、类型)
            path: 当前验证路径 (用于报错)
            
        Raises:
            AssertionError: 当验证失败时
        """
        # 1. 如果预期是字典，进行递归部分匹配 (Subset Match)
        if isinstance(expected, dict):
            if not isinstance(actual, dict):
                raise AssertionError(f"[{path}] 期望类型 dict, 实际是 {type(actual).__name__}")
            
            for key, exp_val in expected.items():
                if key not in actual:
                    raise AssertionError(f"[{path}] 缺失字段: {key}")
                
                ResponseValidator.validate(actual[key], exp_val, f"{path}.{key}")
            return

        # 2. 如果预期是列表，进行严格顺序或长度验证
        # (此处简化为长度+逐项验证，也可扩展为无序包含)
        if isinstance(expected, list):
            if not isinstance(actual, list):
                raise AssertionError(f"[{path}] 期望类型 list, 实际是 {type(actual).__name__}")
            
            if len(expected) != len(actual):
                raise AssertionError(f"[{path}] 列表长度不一致: 期望 {len(expected)}, 实际 {len(actual)}")
            
            for i, (act_item, exp_item) in enumerate(zip(actual, expected)):
                ResponseValidator.validate(act_item, exp_item, f"{path}[{i}]")
            return

        # 3. 特殊值处理 (Any)
        if expected == "*":
            return

        # 4. 正则表达式 (以 regex: 开头)
        if isinstance(expected, str) and expected.startswith("regex:"):
            pattern = expected.replace("regex:", "", 1)
            if not re.match(pattern, str(actual)):
                raise AssertionError(f"[{path}] 正则不匹配: 期望 '{pattern}', 实际 '{actual}'")
            return

        # 5. 基本相等验证
        if actual != expected:
            raise AssertionError(f"[{path}] 值不匹配: 期望 {expected}, 实际 {actual}")
            
        logger.info(f"✓ 验证通过 [{path}]: {actual}")
