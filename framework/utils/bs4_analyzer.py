"""基于 BeautifulSoup 的 HTML 源码分析器（已迁移）

注意：此文件已迁移到 framework/utils/html_parsing/ 模块
为了向后兼容，保留了此文件作为导入接口

推荐使用新模块:
    from framework.utils.html_parsing import (
        BeautifulSoupAnalyzer,
        SmartPage,
        LocatorQuality,
        ElementInfo,
        LocatorSuggestion,
        AnalysisResult,
    )
"""

# 向后兼容的导入
from framework.utils.html_parsing import (
    BeautifulSoupAnalyzer,
    SmartPage,
    LocatorQuality,
    ElementInfo,
    LocatorSuggestion,
    AnalysisResult,
)

# 导出所有公共接口
__all__ = [
    "BeautifulSoupAnalyzer",
    "SmartPage",
    "LocatorQuality",
    "ElementInfo",
    "LocatorSuggestion",
    "AnalysisResult",
]