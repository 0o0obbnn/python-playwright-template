"""HTML 分析器 - BeautifulSoupAnalyzer 类"""

from typing import Dict, List, Optional, Any
from bs4 import BeautifulSoup
from .models import LocatorQuality, ElementInfo, LocatorSuggestion, AnalysisResult
from framework.utils.logger import get_logger

logger = get_logger(__name__)


class BeautifulSoupAnalyzer:
    """基于 BeautifulSoup 的 HTML 分析器"""

    def __init__(self, parser: Optional[str] = None):
        """
        初始化分析器

        Args:
            parser: BeautifulSoup 解析器（None = 自动选择最佳）
                自动选择顺序：lxml > html.parser > html5lib
        """
        # 自动选择最佳解析器
        if parser is None:
            self.parser = self._get_best_parser()
        else:
            self.parser = parser

        self.interactive_tags = {
            'button', 'input', 'select', 'textarea', 'a',
            'checkbox', 'radio', 'option'
        }

        logger.info(f"BeautifulSoup 分析器初始化完成，使用: {self.parser}")

    def _get_best_parser(self) -> str:
        """
        自动获取最佳可用的解析器

        优先级：lxml > html.parser > html5lib

        Returns:
            解析器名称
        """
        # 尝试 lxml（最快）
        try:
            from bs4 import BeautifulSoup
            # 测试是否可用
            BeautifulSoup("", "lxml")
            return "lxml"
        except:
            pass

        # 降级到 html.parser（内置）
        return "html.parser"

    def analyze_element(self, html: str) -> AnalysisResult:
        """
        分析单个 HTML 元素

        Args:
            html: HTML 片段

        Returns:
            AnalysisResult: 详细的分析结果
        """
        # 解析 HTML
        soup = BeautifulSoup(html, self.parser)

        # 获取第一个元素
        element = soup.find()
        if not element:
            return self._empty_result()

        # 提取元素信息
        element_info = self._extract_element_info(element, soup)

        # 生成定位器建议
        suggestions = self._generate_suggestions(element_info)

        # 评估质量和选择最佳
        quality, best_locator, best_code, confidence = self._select_best(suggestions)

        # 生成警告和建议
        warnings, recommendations = self._generate_warnings_and_recommendations(
            element_info, suggestions, quality
        )

        return AnalysisResult(
            element=element_info,
            suggestions=suggestions,
            quality=quality,
            best_locator=best_locator,
            best_code=best_code,
            confidence=confidence,
            warnings=warnings,
            recommendations=recommendations
        )

    def analyze_page(self, html_source: str) -> Dict[str, Any]:
        """
        分析完整页面

        Args:
            html_source: 完整的 HTML 源码

        Returns:
            页面分析报告
        """
        soup = BeautifulSoup(html_source, self.parser)

        # 提取所有交互元素
        interactive_elements = []

        # 查找所有交互元素
        for tag in self.interactive_tags:
            elements = soup.find_all(tag)
            interactive_elements.extend(elements)

        # 分析每个元素
        analyses = []
        for elem in interactive_elements[:50]:  # 限制数量避免太多
            outer_html = str(elem)
            result = self.analyze_element(outer_html)
            analyses.append(result)

        # 生成统计
        stats = self._generate_statistics(analyses)

        # 生成推荐
        recommendations = self._generate_page_recommendations(stats)

        return {
            'total_elements': len(interactive_elements),
            'analyzed': len(analyses),
            'analyses': analyses,
            'statistics': stats,
            'recommendations': recommendations
        }

    def find_best_locator_for_element(self, soup: BeautifulSoup, selector: str) -> str:
        """
        为页面中的特定元素查找最佳定位器

        Args:
            soup: BeautifulSoup 对象
            selector: CSS 选择器

        Returns:
            最佳定位器代码
        """
        element = soup.select_one(selector)
        if not element:
            return "# 元素未找到"

        outer_html = str(element)
        result = self.analyze_element(outer_html)

        return result.best_code

    def _extract_element_info(self, element, soup: BeautifulSoup) -> ElementInfo:
        """提取元素详细信息"""
        # 基本信息
        tag = element.name
        attributes = dict(element.attrs)
        text = element.get_text(strip=True)
        inner_html = str(element.decode_contents()) if element.contents else ""
        outer_html = str(element)

        # 父元素信息
        parent = element.parent
        parent_tag = parent.name if parent else None

        # CSS 路径
        css_path = self._generate_css_path(element, soup)

        # XPath
        xpath = self._generate_xpath(element, soup)

        # 兄弟元素
        siblings = [s.name for s in element.find_siblings() if s.name]

        # 子元素
        children = [c.name for c in element.find_all() if c.name]

        return ElementInfo(
            tag=tag,
            attributes=attributes,
            text=text,
            inner_html=inner_html,
            outer_html=outer_html,
            parent_tag=parent_tag,
            siblings=siblings,
            children=children,
            css_path=css_path,
            xpath=xpath
        )

    def _generate_suggestions(self, info: ElementInfo) -> List[LocatorSuggestion]:
        """生成定位器建议"""
        suggestions = []
        attrs = info.attributes

        # 1. data-testid (最优先)
        if 'data-testid' in attrs:
            test_id = attrs['data-testid']
            suggestions.append(LocatorSuggestion(
                method="data-testid",
                description="使用 data-testid 属性（最稳定）",
                locator=f"[data-testid='{test_id}']",
                playwright_code=f"await page.click('[data-testid=\\\'{test_id}\\\'']')",
                quality=LocatorQuality.EXCELLENT,
                confidence=0.99,
                reason="data-testid 是专门为测试设计的属性，非常稳定"
            ))

        # 2. id (次优先)
        if 'id' in attrs and not attrs['id'].startswith('_'):
            elem_id = attrs['id']
            suggestions.append(LocatorSuggestion(
                method="id",
                description="使用 ID 属性",
                locator=f"#{elem_id}",
                playwright_code=f"await page.click('#{elem_id}')",
                quality=LocatorQuality.GOOD,
                confidence=0.90,
                reason="ID 是唯一的，但可能变化"
            ))

        # 3. text (如果有且唯一)
        if info.text and len(info.text) < 50:
            suggestions.append(LocatorSuggestion(
                method="text",
                description="使用文本内容",
                locator=f'text="{info.text}"',
                playwright_code=f"await page.click('text={info.text}')",
                quality=LocatorQuality.ACCEPTABLE,
                confidence=0.75,
                reason="文本可能重复或变化"
            ))

        # 4. role + name (可访问性)
        if 'role' in attrs or info.tag in ['button', 'input', 'select', 'textarea']:
            role = info.tag if info.tag in ['button', 'input', 'select', 'textarea'] else attrs.get('role', '')
            name = attrs.get('name', attrs.get('aria-label', attrs.get('placeholder', '')))
            if role and name:
                suggestions.append(LocatorSuggestion(
                    method="role",
                    description="使用角色和名称（可访问性）",
                    locator=f"[role='{role}'][name='{name}']",
                    playwright_code=f"await page.click('[role=\\\'{role}\\\''][name=\\\'{name}\\\'']')",
                    quality=LocatorQuality.GOOD,
                    confidence=0.85,
                    reason="基于可访问性，稳定性好"
                ))

        # 5. CSS 选择器（组合属性）
        if attrs:
            selector_parts = []
            for key, value in attrs.items():
                if key in ['class', 'style', 'onclick', 'onload']:
                    continue
                if key == 'data-testid':
                    continue
                selector_parts.append(f'[{key}="{value}"]')
            
            if selector_parts:
                css_selector = ''.join(selector_parts)
                suggestions.append(LocatorSuggestion(
                    method="css",
                    description="使用 CSS 属性选择器",
                    locator=css_selector,
                    playwright_code=f"await page.click('{css_selector}')",
                    quality=LocatorQuality.ACCEPTABLE,
                    confidence=0.70,
                    reason="属性组合选择器，可能脆弱"
                ))

        return suggestions

    def _select_best(self, suggestions: List[LocatorSuggestion]) -> tuple:
        """选择最佳定位器"""
        if not suggestions:
            return LocatorQuality.POOR, "", "", 0.0

        # 按质量和置信度排序
        quality_order = {
            LocatorQuality.EXCELLENT: 1,
            LocatorQuality.GOOD: 2,
            LocatorQuality.ACCEPTABLE: 3,
            LocatorQuality.WEAK: 4,
            LocatorQuality.POOR: 5,
        }

        def sort_key(suggestion):
            return (
                quality_order.get(suggestion.quality, 999),
                -suggestion.confidence
            )

        best = sorted(suggestions, key=sort_key)[0]

        return best.quality, best.locator, best.playwright_code, best.confidence

    def _generate_warnings_and_recommendations(
        self,
        info: ElementInfo,
        suggestions: List[LocatorSuggestion],
        quality: LocatorQuality
    ) -> tuple[List[str], List[str]]:
        """生成警告和建议"""
        warnings = []
        recommendations = []

        # 生成警告
        if quality in [LocatorQuality.WEAK, LocatorQuality.POOR]:
            warnings.append("定位器质量较低，可能不稳定")

        if not info.attributes.get('data-testid'):
            warnings.append("缺少 data-testid 属性，建议添加")

        if info.tag in ['button', 'input'] and not info.attributes.get('aria-label'):
            warnings.append("可访问性元素缺少 aria-label 属性")

        # 生成建议
        recommendations.append("为所有交互元素添加 data-testid 属性")
        recommendations.append("优先使用 data-testid 而非 CSS 选择器")
        recommendations.append("确保定位器在页面重构后仍然有效")

        return warnings, recommendations

    def _generate_statistics(self, analyses: List[AnalysisResult]) -> Dict[str, Any]:
        """生成统计信息"""
        if not analyses:
            return {
                'total': 0,
                'testid_coverage': 0,
                'average_confidence': 0.0,
                'quality_distribution': {}
            }

        testid_count = sum(1 for a in analyses if 'data-testid' in a.element.attributes)
        total_confidence = sum(a.confidence for a in analyses)

        quality_distribution = {}
        for analysis in analyses:
            quality = analysis.quality.value
            quality_distribution[quality] = quality_distribution.get(quality, 0) + 1

        return {
            'total': len(analyses),
            'testid_coverage': (testid_count / len(analyses)) * 100,
            'average_confidence': total_confidence / len(analyses),
            'quality_distribution': quality_distribution
        }

    def _generate_page_recommendations(self, stats: Dict[str, Any]) -> List[str]:
        """生成页面级别的建议"""
        recommendations = []

        if stats['testid_coverage'] < 50:
            recommendations.append(
                f"test-id 覆盖率较低（{stats['testid_coverage']:.0f}%），"
                "建议提升到 80% 以上"
            )

        if stats['average_confidence'] < 0.7:
            recommendations.append(
                f"平均置信度较低（{stats['average_confidence']:.0%}），"
                "建议改进定位器策略"
            )

        if stats['quality_distribution'].get('poor', 0) > 0:
            recommendations.append(
                f"存在 {stats['quality_distribution']['poor']} 个低质量定位器，"
                "需要优化"
            )

        return recommendations

    def _empty_result(self) -> AnalysisResult:
        """返回空结果"""
        return AnalysisResult(
            element=ElementInfo(tag="", attributes={}, text=""),
            suggestions=[],
            quality=LocatorQuality.POOR,
            best_locator="",
            best_code="",
            confidence=0.0,
            warnings=["元素为空"],
            recommendations=["检查 HTML 是否正确"]
        )

    def _generate_css_path(self, element, soup: BeautifulSoup) -> str:
        """生成 CSS 路径"""
        path_parts = []
        current = element

        while current and current.name:
            tag = current.name
            classes = current.get('class', [])
            id_attr = current.get('id', '')

            if id_attr:
                path_parts.insert(0, f"#{id_attr}")
            elif classes:
                class_selector = '.'.join(f'.{c}' for c in classes)
                path_parts.insert(0, f"{tag}{class_selector}")
            else:
                path_parts.insert(0, tag)

            current = current.parent
            if len(path_parts) > 5:  # 限制路径深度
                break

        return ' > '.join(path_parts)

    def _generate_xpath(self, element, soup: BeautifulSoup) -> str:
        """生成 XPath"""
        path_parts = []
        current = element

        while current and current.name:
            tag = current.name
            index = self._get_element_index(current)
            path_parts.insert(0, f"{tag}[{index}]")

            current = current.parent
            if len(path_parts) > 5:  # 限制路径深度
                break

        return '/' + '/'.join(path_parts)

    def _get_element_index(self, element) -> int:
        """获取元素在同标签兄弟元素中的索引"""
        siblings = list(element.parent.find_all(element.name, recursive=False))
        return siblings.index(element) + 1