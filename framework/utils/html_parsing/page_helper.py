"""页面辅助类 - SmartPage 类"""

from typing import Optional, Any, Dict, List
from playwright.async_api import Page
from .models import LocatorQuality, ElementInfo, LocatorSuggestion, AnalysisResult
from .analyzer import BeautifulSoupAnalyzer
from framework.utils.logger import get_logger
from framework.pages.base_page import BasePage

logger = get_logger(__name__)


class SmartPage(BasePage):
    """智能页面类 - 集成 HTML 分析能力"""
    
    def __init__(self, page: Page, parser: Optional[str] = None):
        """
        初始化智能页面
        
        Args:
            page: Playwright 页面对象
            parser: BeautifulSoup 解析器（可选）
        """
        super().__init__(page)
        self.analyzer = BeautifulSoupAnalyzer(parser)
    
    async def analyze_current_element(self, selector: str) -> AnalysisResult:
        """
        分析当前页面上指定元素
        
        Args:
            selector: CSS 选择器
            
        Returns:
            分析结果
        """
        try:
            # 获取元素 HTML
            element = self.page.locator(selector)
            html = await element.inner_html()
            
            # 分析元素
            return self.analyzer.analyze_element(html)
        except Exception as e:
            logger.error(f"分析元素失败: {e}")
            return self._empty_result()
    
    async def find_best_locator(self, selector: str) -> str:
        """
        为指定元素查找最佳定位器
        
        Args:
            selector: 当前 CSS 选择器
            
        Returns:
            推荐的最佳定位器
        """
        result = await self.analyze_current_element(selector)
        return result.best_locator
    
    async def analyze_page_elements(self, max_elements: int = 50) -> Dict[str, Any]:
        """
        分析当前页面的所有交互元素
        
        Args:
            max_elements: 最大分析元素数量
            
        Returns:
            页面分析报告
        """
        try:
            # 获取页面 HTML
            html = await self.page.content()
            
            # 分析页面
            report = self.analyzer.analyze_page(html)
            
            # 限制分析元素数量
            if report['analyzed'] > max_elements:
                report['analyses'] = report['analyses'][:max_elements]
                report['analyzed'] = max_elements
            
            return report
        except Exception as e:
            logger.error(f"分析页面失败: {e}")
            return {
                'total_elements': 0,
                'analyzed': 0,
                'analyses': [],
                'statistics': {},
                'recommendations': [],
                'error': str(e)
            }
    
    async def suggest_improvements(self) -> List[str]:
        """
        为当前页面提供改进建议
        
        Returns:
            改进建议列表
        """
        report = await self.analyze_page_elements()
        
        suggestions = []
        
        # 从页面建议中提取
        suggestions.extend(report.get('recommendations', []))
        
        # 添加通用建议
        suggestions.append("为所有交互元素添加 data-testid 属性")
        suggestions.append("使用语义化 HTML 标签")
        suggestions.append("确保可访问性（aria-label, role 等）")
        
        return suggestions
    
    def _empty_result(self) -> AnalysisResult:
        """返回空结果"""
        return AnalysisResult(
            element=ElementInfo(tag="", attributes={}, text=""),
            suggestions=[],
            quality=LocatorQuality.POOR,
            best_locator="",
            best_code="",
            confidence=0.0,
            warnings=["元素分析失败"],
            recommendations=["检查选择器是否正确"]
        )