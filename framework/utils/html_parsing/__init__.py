"""HTML 解析和分析模块

该模块提供基于 BeautifulSoup 的 HTML 解析、元素分析和定位器推荐功能。

主要组件:
- models: 数据类和枚举定义
- analyzer: HTML 分析器
- page_helper: 页面辅助类
"""

from .models import LocatorQuality, ElementInfo, LocatorSuggestion, AnalysisResult
from .analyzer import BeautifulSoupAnalyzer
from .page_helper import SmartPage

__all__ = [
    "LocatorQuality",
    "ElementInfo",
    "LocatorSuggestion",
    "AnalysisResult",
    "BeautifulSoupAnalyzer",
    "SmartPage",
]