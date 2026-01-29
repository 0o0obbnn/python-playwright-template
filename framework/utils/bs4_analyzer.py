"""
基于 BeautifulSoup 的 HTML 源码分析器

使用 bs4 进行更准确、更强大的 HTML 解析和元素定位推荐
"""

from bs4 import BeautifulSoup
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
from framework.utils.logger import get_logger

logger = get_logger(__name__)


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
                confidence=1.0,
                reason="data-testid 是专门为测试设计的属性，最稳定"
            ))

        # 2. data-test, data-test-id
        for attr in ['data-test', 'data-test-id']:
            if attr in attrs:
                value = attrs[attr]
                suggestions.append(LocatorSuggestion(
                    method=attr,
                    description=f"使用 {attr} 属性",
                    locator=f"[{attr}='{value}']",
                    playwright_code=f"await page.click('[{attr}=\\\'{value}\\\'']')",
                    quality=LocatorQuality.EXCELLENT,
                    confidence=0.95,
                    reason=f"{attr} 也是稳定的测试属性"
                ))

        # 3. ARIA 属性
        aria_attrs = ['aria-label', 'aria-labelledby', 'aria-describedby']
        for aria_attr in aria_attrs:
            if aria_attr in attrs:
                value = attrs[aria_attr]
                suggestions.append(LocatorSuggestion(
                    method=f"aria-{aria_attr.split('-')[1]}",
                    description=f"使用 {aria_attr} 属性（可访问性好）",
                    locator=f"[{aria_attr}='{value}']",
                    playwright_code=f"await page.click('[{aria_attr}=\\\'{value}\\\'']')",
                    quality=LocatorQuality.GOOD,
                    confidence=0.9,
                    reason="ARIA 属性提供良好的可访问性"
                ))

        # 4. Role 属性
        if 'role' in attrs:
            role_value = attrs['role']
            suggestions.append(LocatorSuggestion(
                method="role attribute",
                description="使用 role 属性",
                locator=f"[role='{role_value}']",
                playwright_code=f"await page.click('[role=\\\'{role_value}\\\'']')",
                quality=LocatorQuality.GOOD,
                confidence=0.85,
                reason="role 属性明确元素语义"
            ))

        # 5. ID (检查是否稳定)
        if 'id' in attrs:
            elem_id = attrs['id']
            if self._is_stable_id(elem_id):
                suggestions.append(LocatorSuggestion(
                    method="id",
                    description="使用 ID（语义化）",
                    locator=f"#{elem_id}",
                    playwright_code=f"await page.click('#{elem_id}')",
                    quality=LocatorQuality.ACCEPTABLE,
                    confidence=0.75,
                    reason="ID 是稳定的"
                ))
            else:
                suggestions.append(LocatorSuggestion(
                    method="id (unstable)",
                    description="使用 ID（动态生成，不推荐）",
                    locator=f"#{elem_id}",
                    playwright_code=f"# ⚠️ 动态ID，不推荐: await page.click('#{elem_id}')",
                    quality=LocatorQuality.WEAK,
                    confidence=0.3,
                    reason="ID 可能是动态生成的，不稳定"
                ))

        # 6. Name 属性（表单）
        if 'name' in attrs and info.tag in ['input', 'select', 'textarea', 'button']:
            name = attrs['name']
            suggestions.append(LocatorSuggestion(
                method="name",
                description="使用 name 属性",
                locator=f"[name='{name}']",
                playwright_code=f"await page.fill('[name=\\\'{name}\\\'']', 'value')",
                quality=LocatorQuality.ACCEPTABLE,
                confidence=0.8,
                reason="name 属性对表单元素很有用"
            ))

        # 7. Type 属性（配合其他属性）
        if 'type' in attrs:
            elem_type = attrs['type']
            if info.tag == 'input':
                # 对于 input，type 单独用不够，建议组合
                if 'name' in attrs:
                    suggestions.append(LocatorSuggestion(
                        method="type + name",
                        description="使用 type 和 name 组合",
                        locator=f"input[type='{elem_type}'][name='{attrs['name']}']",
                        playwright_code=f"await page.click(\"input[type=\\\'{elem_type}\\\''][name=\\\'{attrs['name']}\\\'']\")",
                        quality=LocatorQuality.ACCEPTABLE,
                        confidence=0.85,
                        reason="type 和 name 组合更精确"
                    ))

        # 8. Placeholder
        if 'placeholder' in attrs:
            placeholder = attrs['placeholder']
            suggestions.append(LocatorSuggestion(
                method="placeholder",
                description="使用 placeholder 属性",
                locator=f"[placeholder='{placeholder}']",
                playwright_code=f"await page.get_by_placeholder('{placeholder}').fill('value')",
                quality=LocatorQuality.ACCEPTABLE,
                confidence=0.8,
                reason="placeholder 对用户友好"
            ))

        # 9. For/Labels（表单关联）
        if 'for' in attrs and info.tag == 'label':
            label_for = attrs['for']
            suggestions.append(LocatorSuggestion(
                method="label for",
                description="使用 label 的 for 属性",
                locator=f"label[for='{label_for}']",
                playwright_code=f"await page.click(\"label[for=\\\'{label_for}\\\'']\")",
                quality=LocatorQuality.ACCEPTABLE,
                confidence=0.85,
                reason="label 的 for 属性关联到表单元素"
            ))

        # 10. 根据标签类型生成 Playwright 语义化定位器
        role_map = {
            'button': ('button', 'click'),
            'a': ('link', 'click'),
            'input': ('textbox', 'fill'),
            'select': ('combobox', 'select_option'),
            'textarea': ('textbox', 'fill'),
        }

        if info.tag in role_map:
            role, action = role_map[info.tag]

            if info.text and len(info.text) < 50:
                # 有文本，使用 role + name
                suggestions.append(LocatorSuggestion(
                    method="role + text",
                    description="使用 Playwright 语义化定位器（推荐）",
                    locator=f"get_by_role('{role}', name='{info.text}')",
                    playwright_code=f"await page.get_by_role('{role}', name='{info.text}').{action}(...)",
                    quality=LocatorQuality.GOOD,
                    confidence=0.85,
                    reason="Playwright 语义化定位器可读性好"
                ))

            # 即使没有文本，也可以用 role
            suggestions.append(LocatorSuggestion(
                method=f"role ({role})",
                description=f"使用 get_by_role('{role}')",
                locator=f"get_by_role('{role}')",
                playwright_code=f"await page.get_by_role('{role}').{action}(...)",
                quality=LocatorQuality.ACCEPTABLE,
                confidence=0.7,
                reason=f"基于标签推断为 {role}"
            ))

        # 11. 使用文本定位
        if info.text and len(info.text) < 50:
            # 精确文本匹配
            suggestions.append(LocatorSuggestion(
                method="text (exact)",
                description="使用精确文本匹配",
                locator=f"get_by_text('{info.text}', exact=True)",
                playwright_code=f"await page.get_by_text('{info.text}', exact=True).click()",
                quality=LocatorQuality.ACCEPTABLE,
                confidence=0.75,
                reason="精确文本匹配"
            ))

        # 12. CSS 选择器（类名）
        if 'class' in attrs:
            classes = attrs['class'].split()
            semantic_classes = [c for c in classes if not self._is_utility_class(c)]

            if semantic_classes:
                # 优先使用第一个语义化类
                best_class = semantic_classes[0]
                suggestions.append(LocatorSuggestion(
                    method="class",
                    description=f"使用 CSS 类（选择器: .{best_class}）",
                    locator=f".{best_class}",
                    playwright_code=f"await page.click('.{best_class}')",
                    quality=LocatorQuality.WEAK,
                    confidence=0.6,
                    reason=f"CSS 类可能变化，建议使用 data-testid"
                ))

                # 如果有多个语义类，可以组合
                if len(semantic_classes) >= 2:
                    combo = '.'.join(semantic_classes[:2])
                    suggestions.append(LocatorSuggestion(
                        method="class (combined)",
                        description=f"使用组合 CSS 类（更精确）",
                        locator=f".{combo}",
                        playwright_code=f"await page.click('.{combo}')",
                        quality=LocatorQuality.WEAK,
                        confidence=0.65,
                        reason="组合类更精确但仍然可能变化"
                    ))

        # 13. CSS 路径（如果元素在父元素内）
        if info.parent_tag and info.css_path:
            suggestions.append(LocatorSuggestion(
                method="css path",
                description=f"使用 CSS 路径（相对定位）",
                locator=info.css_path,
                playwright_code=f"await page.locator('{info.css_path}').click()",
                quality=LocatorQuality.WEAK,
                confidence=0.5,
                reason="CSS 路径可能脆弱，添加 data-testid 更好"
            ))

        # 14. XPath（最后的选择）
        if info.xpath:
            suggestions.append(LocatorSuggestion(
                method="xpath",
                description="使用 XPath（灵活但脆弱）",
                locator=info.xpath,
                playwright_code=f"await page.click('xpath={info.xpath}')",
                quality=LocatorQuality.WEAK,
                confidence=0.5,
                reason="XPath 强大但脆弱，优先考虑其他方式"
            ))

        return suggestions

    def _is_stable_id(self, elem_id: str) -> bool:
        """判断 ID 是否稳定"""
        import re

        # 检查是否包含大量数字（可能是动态生成）
        if re.search(r'\d{4,}', elem_id):
            return False

        # 检查常见的前端框架动态ID模式
        unstable_patterns = [
            r'^[a-z]+-[a-z0-9]+-\d+$',  # react: abc-def-123
            r'^_\w+_\d+_$',           # vue: _abc_123_
            r'^auto\d*',               # auto123
            r'^\w+-\w+-\d+$',          # id-name-123
            r'.*uuid.*',               # 包含uuid
            r'.*auto.*',               # 包含auto
        ]

        for pattern in unstable_patterns:
            if re.match(pattern, elem_id, re.IGNORECASE):
                return False

        return True

    def _is_utility_class(self, class_name: str) -> bool:
        """判断是否是工具类（如 Tailwind CSS）"""
        import re

        utility_patterns = [
            r'^[mp][tblrxy]?-\d+$',      # spacing: m-4, p-2, mt-4
            r'^text-\w+$',                # text utilities
            r'^bg-\w+$',                  # background
            r'^flex$|^grid$',            # layout
            r'^w-\d+$|^h-\d+$',          # width/height
            r'^font-\w+$',                # typography
            r'^rounded?\w*$',            # border radius
            r'^shadow?\w*$',             # box shadow
        ]

        return any(re.match(pattern, class_name) for pattern in utility_patterns)

    def _generate_css_path(self, element, soup) -> str:
        """生成 CSS 路径"""
        path_parts = []
        current = element

        # 最多往上追溯3层
        depth = 0
        while current and current.name and depth < 3:
            # 如果元素有 ID，使用 ID
            if current.get('id'):
                path_parts.insert(0, f"#{current['id']}")
                break

            # 如果元素有类，使用第一个语义化类
            if current.get('class'):
                classes = current['class'].split()
                semantic = [c for c in classes if not self._is_utility_class(c)]
                if semantic:
                    path_parts.insert(0, f".{semantic[0]}")
                    break

            # 否则使用标签名
            path_parts.insert(0, current.name)

            current = current.parent
            depth += 1

        return ' > '.join(path_parts) if path_parts else element.name

    def _generate_xpath(self, element, soup) -> str:
        """生成 XPath"""
        # 简化的 XPath 生成
        parts = []

        if element.get('id'):
            return f"//*[@id='{element['id']}']"

        # 使用标签和属性
        tag = element.name
        attrs = []

        # 优先使用关键属性
        for attr in ['name', 'class', 'data-testid', 'type']:
            if element.get(attr):
                attrs.append(f"@{attr}='{element[attr]}'")

        if attrs:
            attr_str = ' and '.join(attrs)
            return f"//{tag}[{attr_str}]"

        return f"//{tag}"

    def _select_best(self, suggestions: List[LocatorSuggestion]) -> Tuple:
        """选择最佳定位器"""
        if not suggestions:
            return (LocatorQuality.POOR, "", "", 0.0)

        # 按置信度排序
        sorted_suggestions = sorted(suggestions, key=lambda x: x.confidence, reverse=True)
        best = sorted_suggestions[0]

        return (
            best.quality,
            best.locator,
            best.playwright_code,
            best.confidence
        )

    def _generate_warnings_and_recommendations(
        self,
        info: ElementInfo,
        suggestions: List[LocatorSuggestion],
        quality: LocatorQuality
    ) -> Tuple[List[str], List[str]]:
        """生成警告和推荐"""
        warnings = []
        recommendations = []

        # 检查动态ID
        if 'id' in info.attributes and not self._is_stable_id(info.attributes['id']):
            warnings.append(f"⚠️ 检测到可能的动态ID: {info.attributes['id']}")
            recommendations.append("考虑添加 data-testid 属性以提高稳定性")

        # 检查纯工具类
        if 'class' in info.attributes:
            classes = info.attributes['class'].split()
            if all(self._is_utility_class(c) for c in classes):
                warnings.append("⚠️ 检测到纯工具类（如 Tailwind CSS）")
                recommendations.append("添加语义化类名或 data-testid")

        # 检查质量
        if quality == LocatorQuality.POOR:
            recommendations.append("强烈建议添加 data-testid 属性")
        elif quality == LocatorQuality.WEAK:
            recommendations.append("建议添加 data-testid 或使用更稳定的属性")

        # 检查是否可交互
        if info.tag not in self.interactive_tags:
            warnings.append(f"⚠️ {info.tag} 不是典型的交互元素")

        return warnings, recommendations

    def _generate_statistics(self, analyses: List[AnalysisResult]) -> Dict[str, Any]:
        """生成统计信息"""
        total = len(analyses)
        if total == 0:
            return {}

        quality_counts = {}
        confidence_sum = 0

        for analysis in analyses:
            quality = analysis.quality.value
            quality_counts[quality] = quality_counts.get(quality, 0) + 1
            confidence_sum += analysis.confidence

        # 计算 test-id 覆盖率
        excellent_count = quality_counts.get('excellent', 0)
        testid_coverage = (excellent_count / total * 100) if total > 0 else 0

        return {
            'total_elements': total,
            'quality_distribution': quality_counts,
            'testid_coverage': round(testid_coverage, 2),
            'average_confidence': round(confidence_sum / total, 2) if total > 0 else 0
        }

    def _generate_page_recommendations(self, stats: Dict[str, Any]) -> List[str]:
        """生成页面级推荐"""
        recommendations = []

        testid_coverage = stats.get('testid_coverage', 0)

        if testid_coverage >= 80:
            recommendations.append("✅ data-testid 覆盖率优秀（≥80%），测试稳定性有保障")
        elif testid_coverage >= 50:
            recommendations.append(f"⚠️ data-testid 覆盖率一般（{testid_coverage}%），建议提高到80%以上")
        else:
            recommendations.append(f"❌ data-testid 覆盖率较低（{testid_coverage}%），强烈建议添加")

        avg_confidence = stats.get('average_confidence', 0)
        if avg_confidence >= 0.8:
            recommendations.append("✅ 平均定位器质量良好")
        elif avg_confidence >= 0.6:
            recommendations.append("⚠️ 平均定位器质量中等，有改进空间")
        else:
            recommendations.append("❌ 平均定位器质量较低，需要优化")

        return recommendations

    def _empty_result(self) -> AnalysisResult:
        """返回空结果"""
        return AnalysisResult(
            element=ElementInfo(tag=""),
            suggestions=[],
            quality=LocatorQuality.POOR,
            best_locator="",
            best_code="# 无法解析HTML",
            confidence=0.0,
            warnings=["⚠️ 无法解析 HTML"],
            recommendations=["请检查 HTML 格式"]
        )


# ============================================================================
# 便捷函数
# ============================================================================

def analyze_html(html: str, parser: str = "html.parser") -> AnalysisResult:
    """
    快速分析 HTML 元素

    Args:
        html: HTML 字符串
        parser: BeautifulSoup 解析器

    Returns:
        分析结果
    """
    analyzer = BeautifulSoupAnalyzer(parser)
    return analyzer.analyze_element(html)


def analyze_page(html_source: str, parser: str = "html.parser") -> Dict[str, Any]:
    """
    快速分析整个页面

    Args:
        html_source: 完整的 HTML 源码
        parser: BeautifulSoup 解析器

    Returns:
        页面分析报告
    """
    analyzer = BeautifulSoupAnalyzer(parser)
    return analyzer.analyze_page(html_source)


# ============================================================================
# 使用示例
# ============================================================================

"""
示例1: 分析单个元素
--------------------
from framework.utils.bs4_analyzer import analyze_html

html = '<button data-testid="submit" class="btn-primary">提交</button>'
result = analyze_html(html)

print(f"质量: {result.quality.value}")
print(f"最佳定位器: {result.best_locator}")
print(f"推荐代码: {result.best_code}")
print(f"置信度: {result.confidence:.0%}")

for warning in result.warnings:
    print(f"警告: {warning}")


示例2: 分析整个页面
--------------------
from framework.utils.bs4_analyzer import analyze_page

with open('page.html', 'r', encoding='utf-8') as f:
    html_source = f.read()

report = analyze_page(html_source)

print(f"总元素: {report['total_elements']}")
print(f"test-id 覆盖率: {report['statistics']['testid_coverage']}%")
print(f"平均置信度: {report['statistics']['average_confidence']}")

for rec in report['recommendations']:
    print(f"建议: {rec}")


示例3: 在页面对象中使用
-------------------------
from framework.utils.bs4_analyzer import BeautifulSoupAnalyzer

class SmartPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.analyzer = BeautifulSoupAnalyzer()

    async def analyze_element(self, selector: str):
        # 获取元素HTML
        element = self.page.locator(selector).first
        html = await element.evaluate("el => el.outerHTML")

        # 分析
        result = self.analyzer.analyze_element(html)

        # 输出结果
        print(f"\n📊 元素分析: {selector}")
        print(f"质量: {result.quality.value}")
        print(f"推荐: {result.best_code}")

        return result


示例4: 比较不同解析器
-------------------------
from framework.utils.bs4_analyzer import analyze_html

html = '<div class="container"><button id="btn">点击</button></div>'

# 使用 html.parser (内置)
result1 = analyze_html(html, parser="html.parser")

# 使用 lxml (更快，需要安装)
try:
    result2 = analyze_html(html, parser="lxml")
except:
    print("需要安装 lxml: pip install lxml")

# 使用 html5lib (最宽容，需要安装)
try:
    result3 = analyze_html(html, parser="html5lib")
except:
    print("需要安装 html5lib: pip install html5lib")


示例5: 提取元素所有属性
---------------------------
from bs4 import BeautifulSoup

html = '<button id="submit" class="btn btn-primary" data-testid="submit-btn">提交</button>'
soup = BeautifulSoup(html, "html.parser")
button = soup.find()

# 获取所有属性
print(button.attrs)
# {'id': 'submit', 'class': ['btn', 'btn-primary'], 'data-testid': 'submit-btn'}

# 获取特定属性
print(button['id'])  # submit
print(button.get('data-testid'))  # submit-btn
print(button.get('class'))  # ['btn', 'btn-primary']

# 检查属性是否存在
print(button.has_attr('data-testid'))  # True
print('aria-label' in button.attrs)  # False
"""
