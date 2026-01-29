"""
HTML 源码分析器 - 从页面源码反推最佳元素定位策略

通过分析 HTML 结构、属性、可访问性特性，推荐最稳定的定位器
"""

import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
from framework.utils.logger import get_logger

logger = get_logger(__name__)


class LocatorQuality(Enum):
    """定位器质量等级"""
    EXCELLENT = "excellent"  # data-testid
    GOOD = "good"           # ARIA, role
    ACCEPTABLE = "acceptable"  # label, placeholder
    WEAK = "weak"           # ID, class
    POOR = "poor"           # 需要改进


@dataclass
class ElementAnalysis:
    """元素分析结果"""
    tag: str
    attributes: Dict[str, str]
    text: str
    locator_suggestions: List[Dict[str, Any]]
    quality: LocatorQuality
    recommended_locator: str
    recommended_code: str
    confidence: float  # 0-1，推荐置信度


class HTMLSourceAnalyzer:
    """HTML 源码分析器"""

    def __init__(self):
        self.interactive_tags = {
            'button', 'input', 'select', 'textarea', 'a',
            'checkbox', 'radio', 'option'
        }

    def analyze_element(self, html: str) -> ElementAnalysis:
        """
        分析单个 HTML 元素

        Args:
            html: HTML 字符串

        Returns:
            ElementAnalysis: 分析结果
        """
        # 解析标签和属性
        tag, attrs, text = self._parse_html_element(html)

        # 生成定位器建议
        suggestions = []
        quality = LocatorQuality.POOR
        recommended = ""
        code = ""
        confidence = 0.0

        # 1. 检查 data-testid (最佳)
        if 'data-testid' in attrs:
            test_id = attrs['data-testid']
            suggestions.append({
                'method': 'data-testid',
                'locator': f"[data-testid='{test_id}']",
                'code': f"await page.click('[data-testid=\\\'{test_id}\\\'']')",
                'quality': LocatorQuality.EXCELLENT,
                'confidence': 1.0
            })
            quality = LocatorQuality.EXCELLENT
            recommended = f"[data-testid='{test_id}']"
            code = f"await page.click('[data-testid=\\\'{test_id}\\\'']')"
            confidence = 1.0

        # 2. 检查 ARIA 属性
        if 'aria-label' in attrs:
            aria_label = attrs['aria-label']
            suggestions.append({
                'method': 'aria-label',
                'locator': f"[aria-label='{aria_label}']",
                'code': f"await page.click('[aria-label=\\\'{aria_label}\\\'']')",
                'quality': LocatorQuality.GOOD,
                'confidence': 0.9
            })

        # 3. 检查 role 属性
        if 'role' in attrs:
            role_value = attrs['role']
            suggestions.append({
                'method': 'role attribute',
                'locator': f"[role='{role_value}']",
                'code': f"await page.click('[role=\\\'{role_value}\\\'']')",
                'quality': LocatorQuality.GOOD,
                'confidence': 0.85
            })

        # 4. 检查 ID
        if 'id' in attrs:
            elem_id = attrs['id']
            is_stable = self._is_stable_id(elem_id)
            if is_stable:
                suggestions.append({
                    'method': 'id',
                    'locator': f"#{elem_id}",
                    'code': f"await page.click('#{elem_id}')",
                    'quality': LocatorQuality.ACCEPTABLE,
                    'confidence': 0.7
                })
            else:
                suggestions.append({
                    'method': 'id (unstable)',
                    'locator': f"#{elem_id}",
                    'code': f"# 动态ID，不推荐: await page.click('#{elem_id}')",
                    'quality': LocatorQuality.WEAK,
                    'confidence': 0.3
                })

        # 5. 检查 name 属性（表单）
        if 'name' in attrs:
            name = attrs['name']
            suggestions.append({
                'method': 'name',
                'locator': f"[name='{name}']",
                'code': f"await page.fill('[name=\\\'{name}\\\'']', 'value')",
                'quality': LocatorQuality.ACCEPTABLE,
                'confidence': 0.75
            })

        # 6. 检查 placeholder
        if 'placeholder' in attrs:
            placeholder = attrs['placeholder']
            suggestions.append({
                'method': 'placeholder',
                'locator': f"[placeholder='{placeholder}']",
                'code': f"await page.get_by_placeholder('{placeholder}').fill('value')",
                'quality': LocatorQuality.ACCEPTABLE,
                'confidence': 0.8
            })

        # 7. 检查 type 属性
        if 'type' in attrs:
            elem_type = attrs['type']
            suggestions.append({
                'method': 'type',
                'locator': f"[type='{elem_type}']",
                'code': f"# 配合其他属性使用: page.locator('[type=\\\'{elem_type}\\\''][name=\\\'xxx\\\'']')",
                'quality': LocatorQuality.WEAK,
                'confidence': 0.5
            })

        # 8. 检查 class
        if 'class' in attrs:
            classes = attrs['class'].split()
            semantic_classes = [c for c in classes if not self._is_utility_class(c)]
            if semantic_classes:
                for cls in semantic_classes[:2]:  # 只取前2个语义化类
                    suggestions.append({
                        'method': 'class',
                        'locator': f".{cls}",
                        'code': f"await page.click('.{cls}')",
                        'quality': LocatorQuality.WEAK,
                        'confidence': 0.6
                    })

        # 9. 基于标签和文本
        if tag and text:
            if tag in ['button', 'a']:
                suggestions.append({
                    'method': 'role + text',
                    'locator': f"get_by_role('{tag}', name='{text}')",
                    'code': f"await page.get_by_role('{tag}', name='{text}').click()",
                    'quality': LocatorQuality.GOOD,
                    'confidence': 0.85
                })

        # 10. 基于标签的 role
        if tag:
            role_map = {
                'button': 'button',
                'a': 'link',
                'input': 'textbox',
                'select': 'combobox',
                'textarea': 'textbox',
            }
            if tag in role_map:
                role = role_map[tag]
                suggestions.append({
                    'method': 'role (tag-based)',
                    'locator': f"get_by_role('{role}')",
                    'code': f"await page.get_by_role('{role}').click()",
                    'quality': LocatorQuality.ACCEPTABLE,
                    'confidence': 0.7
                })

        # 如果没有找到好的定位器，给出建议
        if not suggestions:
            suggestions.append({
                'method': 'recommendation',
                'locator': 'N/A',
                'code': "# 建议添加 data-testid 属性",
                'quality': LocatorQuality.POOR,
                'confidence': 0.0
            })

        # 选择最佳推荐
        if suggestions:
            best = max(suggestions, key=lambda x: x['confidence'])
            if best['confidence'] > confidence:
                recommended = best['locator']
                code = best['code']
                confidence = best['confidence']
                quality = best['quality']

        return ElementAnalysis(
            tag=tag,
            attributes=attrs,
            text=text,
            locator_suggestions=suggestions,
            quality=quality,
            recommended_locator=recommended,
            recommended_code=code,
            confidence=confidence
        )

    def _parse_html_element(self, html: str) -> tuple[str, Dict[str, str], str]:
        """解析 HTML 元素"""
        # 提取标签
        tag_match = re.match(r'<(\w+)', html, re.IGNORECASE)
        tag = tag_match.group(1).lower() if tag_match else ""

        # 提取所有属性
        attrs = {}
        attr_pattern = r'(\w+)=["\']([^"\']*)["\']'
        for match in re.finditer(attr_pattern, html, re.IGNORECASE):
            attr_name = match.group(1).lower()
            attr_value = match.group(2)
            attrs[attr_name] = attr_value

        # 提取文本内容（简单处理）
        text_match = re.search(r'>([^<]+)<', html)
        text = text_match.group(1).strip() if text_match else ""

        return tag, attrs, text

    def _is_stable_id(self, elem_id: str) -> bool:
        """判断 ID 是否稳定"""
        # 检查是否包含数字序列（可能是动态生成）
        if re.search(r'\d{4,}', elem_id):
            return False

        # 检查是否是常见的前端框架生成的ID
        unstable_patterns = [
            r'^[a-z]+-[a-z0-9]+-\d+$',  # react-style: abc-def-123
            r'^_\w+_\d+_$',           # vue-style: _abc_123_
            r'auto\d*',               # auto123
        ]
        for pattern in unstable_patterns:
            if re.match(pattern, elem_id, re.IGNORECASE):
                return False

        return True

    def _is_utility_class(self, class_name: str) -> bool:
        """判断是否是工具类（如 Tailwind）"""
        utility_patterns = [
            r'^[mp][tblr]?',           # margin/padding
            r'^text$',                 # text utilities
            r'^bg-',                   # background
            r'^flex$',                 # flexbox
            r'^grid$',                 # grid
            r'^w-\d+$',                # width
            r'^h-\d+$',                # height
            r'^p[xytrbl]-?\d*$',       # padding utilities
        ]
        return any(re.match(pattern, class_name) for pattern in utility_patterns)

    def analyze_page_source(self, html_source: str) -> Dict[str, Any]:
        """
        分析整个页面源码

        Args:
            html_source: 完整的 HTML 源码

        Returns:
            页面分析报告
        """
        # 提取所有交互元素
        interactive_elements = self._extract_interactive_elements(html_source)

        analyses = []
        for elem_html in interactive_elements:
            analysis = self.analyze_element(elem_html)
            analyses.append(analysis)

        # 生成统计
        stats = self._generate_statistics(analyses)

        return {
            'total_elements': len(interactive_elements),
            'analyses': analyses,
            'statistics': stats,
            'recommendations': self._generate_recommendations(stats)
        }

    def _extract_interactive_elements(self, html: str) -> List[str]:
        """提取所有交互元素"""
        elements = []

        # 匹配常见交互元素标签
        patterns = [
            r'<button[^>]*>.*?</button>',
            r'<input[^>]*/?>',
            r'<select[^>]*>.*?</select>',
            r'<textarea[^>]*>.*?</textarea>',
            r'<a[^>]*href[^>]*>.*?</a>',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, html, re.DOTALL | re.IGNORECASE)
            elements.extend(matches)

        return elements

    def _generate_statistics(self, analyses: List[ElementAnalysis]) -> Dict[str, Any]:
        """生成统计信息"""
        total = len(analyses)
        if total == 0:
            return {}

        quality_counts = {}
        for analysis in analyses:
            quality = analysis.quality.value
            quality_counts[quality] = quality_counts.get(quality, 0) + 1

        # 计算覆盖率
        testid_coverage = quality_counts.get('excellent', 0) / total * 100

        return {
            'total_elements': total,
            'quality_distribution': quality_counts,
            'testid_coverage': round(testid_coverage, 2),
            'average_confidence': round(
                sum(a.confidence for a in analyses) / total, 2
            )
        }

    def _generate_recommendations(self, stats: Dict[str, Any]) -> List[str]:
        """生成改进建议"""
        recommendations = []

        testid_coverage = stats.get('testid_coverage', 0)

        if testid_coverage < 50:
            recommendations.append(
                f"⚠️  data-testid 覆盖率仅 {testid_coverage}%，建议提高到 80% 以上"
            )

        if testid_coverage < 30:
            recommendations.append(
                "❌ 缺少测试属性，建议为所有交互元素添加 data-testid"
            )

        if testid_coverage >= 80:
            recommendations.append(
                "✅ data-testid 覆盖率良好，测试稳定性有保障"
            )

        return recommendations


class SourceCodeLocatorGenerator:
    """从源码生成定位器"""

    def __init__(self):
        self.analyzer = HTMLSourceAnalyzer()

    def generate_from_html(self, html_snippet: str) -> str:
        """
        从 HTML 片段生成定位器代码

        Args:
            html_snippet: HTML 片段

        Returns:
            生成的代码
        """
        analysis = self.analyzer.analyze_element(html_snippet)

        output = []
        output.append(f"# 元素分析: <{analysis.tag}>")
        output.append(f"# 质量: {analysis.quality.value.upper()} ({analysis.confidence:.0%} 置信度)")
        output.append("")

        if analysis.text:
            output.append(f"# 文本: {analysis.text}")
            output.append("")

        output.append("# 所有建议:")

        for i, suggestion in enumerate(analysis.locator_suggestions, 1):
            quality_icon = {
                LocatorQuality.EXCELLENT: "⭐⭐⭐⭐⭐",
                LocatorQuality.GOOD: "⭐⭐⭐⭐",
                LocatorQuality.ACCEPTABLE: "⭐⭐⭐",
                LocatorQuality.WEAK: "⭐⭐",
                LocatorQuality.POOR: "⭐",
            }
            output.append(f"\n# 方案{i}: {suggestion['method']} {quality_icon.get(suggestion['quality'], '')}")

            if 'locator' in suggestion:
                output.append(f"# 选择器: {suggestion['locator']}")

            if 'code' in suggestion:
                output.append(suggestion['code'])

        output.append("\n" + "="*60)
        output.append(f"# 推荐使用 (置信度: {analysis.confidence:.0%}):")
        output.append(analysis.recommended_code)

        return "\n".join(output)


# ============================================================================
# 使用示例
# ============================================================================

"""
示例1: 分析单个元素
--------------------
from framework.utils.source_analyzer import SourceCodeLocatorGenerator

generator = SourceCodeLocatorGenerator()

html = '<button id="submit" class="btn btn-primary">提交</button>'
code = generator.generate_from_html(html)
print(code)


示例2: 分析整个页面
--------------------
from framework.utils.source_analyzer import HTMLSourceAnalyzer

analyzer = HTMLSourceAnalyzer()

with open('page.html', 'r', encoding='utf-8') as f:
    html_source = f.read()

report = analyzer.analyze_page_source(html_source)
print(f"总元素数: {report['total_elements']}")
print(f"统计: {report['statistics']}")
print(f"建议: {report['recommendations']}")


示例3: 在测试中使用
--------------------
from framework.utils.source_analyzer import SourceCodeLocatorGenerator

# 从浏览器获取HTML后分析
html = await page.content()
generator = SourceCodeLocatorGenerator()

# 找到需要的元素HTML片段，然后分析
element_html = '<button data-testid="submit-btn">提交</button>'
print(generator.generate_from_html(element_html))
"""
