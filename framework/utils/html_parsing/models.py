"""HTML 解析相关的数据类和枚举"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional

class LocatorQuality(Enum):
    """定位器质量等级"""
    EXCELLENT = "excellent"
    GOOD = "good"
    ACCEPTABLE = "acceptable"
    WEAK = "weak"
    POOR = "poor"


@dataclass
class ElementInfo:
    """元素信息"""
    tag: str
    attributes: Dict[str, str] = field(default_factory=dict)
    text: str = ""
    inner_html: str = ""
    outer_html: str = ""
    parent_tag: Optional[str] = None
    siblings: List[str] = field(default_factory=list)
    children: List[str] = field(default_factory=list)
    css_path: str = ""
    xpath: str = ""


@dataclass
class LocatorSuggestion:
    """定位器建议"""
    method: str
    description: str
    locator: str
    playwright_code: str
    quality: LocatorQuality
    confidence: float
    reason: str = ""


@dataclass
class AnalysisResult:
    """分析结果"""
    element: ElementInfo
    suggestions: List[LocatorSuggestion]
    quality: LocatorQuality
    best_locator: str
    best_code: str
    confidence: float
    warnings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)

