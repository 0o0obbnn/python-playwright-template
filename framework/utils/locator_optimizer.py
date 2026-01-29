"""
智能选择器优化工具

自动优化 Playwright codegen 生成的选择器
将不稳定的低质量选择器转换为高质量稳定选择器
"""

import re
from typing import Optional, Tuple
from framework.utils.logger import get_logger

logger = get_logger(__name__)


class SelectorOptimizer:
    """选择器优化器"""

    # 低质量选择器模式
    BAD_PATTERNS = {
        # 动态生成的 ID
        r'#[a-z]+-[a-z0-9]+-\d+': "动态ID，需要语义化ID或data-testid",

        # nth 选择器
        r'.*>>\s*nth=\d+$': "索引选择器不稳定，建议使用文本或属性定位",

        # 过深的嵌套 (>3层)
        r'(\w+\s*[>+]\s*){4,}': "选择器嵌套过深，建议添加 data-testid",

        # 仅使用样式类
        r'^\.((bg|text|p|m)-(xl|lg|md|sm|xs))+$': "纯样式类不稳定，建议使用语义化类或data-testid",

        # 包含随机字符串
        r'.*[a-f0-9]{8,}.*': "可能包含随机字符串，建议使用稳定属性",
    }

    # 选择器优先级
    SELECTOR_PRIORITY = {
        # 最高优先级
        'data-testid': 100,
        'data-test': 95,
        'data-test-id': 90,

        # ARIA 属性
        'aria-label': 85,
        'aria-labelledby': 80,

        # 表单相关
        'name': 75,
        'id': 70,
        'placeholder': 65,

        # 其他
        'role': 60,
        'text': 50,
        'class': 30,
    }

    @classmethod
    def analyze_selector(cls, selector: str) -> dict:
        """
        分析选择器质量

        返回:
            {
                'quality': 'good' | 'warning' | 'bad',
                'issues': [问题列表],
                'suggestions': [建议列表],
                'score': 0-100 分数
            }
        """
        issues = []
        suggestions = []
        score = 100

        # 检查低质量模式
        for pattern, message in cls.BAD_PATTERNS.items():
            if re.search(pattern, selector, re.IGNORECASE):
                issues.append(message)
                score -= 30

        # 检查是否有好的属性
        if 'data-testid' in selector:
            score += 20
        elif 'aria-label' in selector or 'aria-labelledby' in selector:
            score += 15
        elif 'id=' in selector or selector.startswith('#'):
            score += 10
        elif 'placeholder=' in selector:
            score += 5
        elif 'class=' in selector or selector.startswith('.'):
            score -= 10

        # 检查是否使用 text
        if 'getByText' in selector or 'get_by_text' in selector:
            score -= 5

        # 评级
        if score >= 80:
            quality = 'good'
        elif score >= 50:
            quality = 'warning'
        else:
            quality = 'bad'

        # 生成建议
        if quality == 'bad':
            suggestions.append("考虑添加 data-testid 属性")
            suggestions.append("使用 ARIA 属性提高可访问性")
            suggestions.append("使用语义化的 ID 或 class")

        if quality == 'warning':
            suggestions.append("当前选择器可用，但建议优化")
            suggestions.append("考虑使用 data-testid 提高稳定性")

        return {
            'quality': quality,
            'issues': issues,
            'suggestions': suggestions,
            'score': max(0, min(100, score))
        }

    @classmethod
    def optimize_selector(cls, original: str, context: str = "") -> Tuple[str, str]:
        """
        优化选择器

        Args:
            original: 原始选择器
            context: 上下文信息（可选）

        Returns:
            (优化后的选择器, 优化说明)
        """
        # 移除 nth=
        if '>>' in original and 'nth=' in original:
            optimized = re.sub(r'\s*>>\s*nth=\d+', '', original)
            return optimized, "移除了不稳定的 nth= 索引"

        # 简化深层嵌套
        if original.count('>') >= 3:
            # 建议使用更简洁的选择器
            return original, "选择器嵌套过深，建议添加 data-testid"

        # 处理 text 选择器
        if 'getByText' in original or 'get_by_text' in original:
            return original, "文本选择器 - 考虑使用 data-testid"

        # 已经是好的选择器
        return original, "选择器质量良好"

    @classmethod
    def generate_playwright_code(cls, selector: str, action: str = "click") -> str:
        """
        生成优化的 Playwright 代码

        Args:
            selector: 选择器
            action: 操作类型 (click, fill, etc.)

        Returns:
            生成的代码字符串
        """
        if action == "click":
            return f"await page.click('{selector}')"
        elif action == "fill":
            return f"await page.fill('{selector}', 'value')"
        elif action == "get":
            return f"page.locator('{selector}')"
        else:
            return f"# 未知操作: {action}"


class SmartLocator:
    """智能定位器 - 提供更好的定位策略"""

    def __init__(self, page):
        self.page = page

    async def get_by_test_id(self, test_id: str):
        """使用 data-testid 定位（推荐）"""
        return self.page.locator(f"[data-testid='{test_id}']")

    async def get_by_aria(self, role: str, name: str = ""):
        """使用 ARIA 角色和名称定位"""
        if name:
            return self.page.get_by_role(role, name=name)
        return self.page.get_by_role(role)

    async def get_by_label(self, label: str):
        """使用 label 文本定位"""
        return self.page.get_by_label(label)

    async def get_by_placeholder(self, placeholder: str):
        """使用 placeholder 定位"""
        return self.page.get_by_placeholder(placeholder)

    async def find_best_locator(self, element_info: dict) -> Optional:
        """
        根据元素信息找到最佳定位器

        Args:
            element_info: 元素信息字典
                {
                    'text': '显示文本',
                    'role': 'button',
                    'aria_label': '按钮标签',
                    'placeholder': '占位符',
                    'id': '元素ID',
                    'class': 'CSS类',
                    'data_testid': '测试ID'
                }

        Returns:
            最佳定位器
        """
        # 优先级1: data-testid
        if element_info.get('data_testid'):
            return await self.get_by_test_id(element_info['data_testid'])

        # 优先级2: aria-label + role
        if element_info.get('aria_label') and element_info.get('role'):
            return await self.get_by_aria(
                element_info['role'],
                element_info['aria_label']
            )

        # 优先级3: role + text
        if element_info.get('role') and element_info.get('text'):
            return await self.get_by_aria(
                element_info['role'],
                element_info['text']
            )

        # 优先级4: placeholder
        if element_info.get('placeholder'):
            return await self.get_by_placeholder(element_info['placeholder'])

        # 优先级5: label
        if element_info.get('label'):
            return await self.get_by_label(element_info['label'])

        # 优先级6: ID (检查是否是动态ID)
        if element_info.get('id'):
            elem_id = element_info['id']
            # 简单检查是否是动态ID
            if not re.match(r'^[a-z]+-[a-z0-9]+-\d+$', elem_id):
                return self.page.locator(f"#{elem_id}")

        # 降级：返回第一个非空属性
        for key in ['aria_label', 'role', 'text', 'placeholder', 'id']:
            if element_info.get(key):
                return self.page.locator(f"[{key}='{element_info[key]}']")

        return None


# ============================================================================
# 使用示例
# ============================================================================

"""
示例1: 分析选择器质量
--------------------
from framework.utils.locator_optimizer import SelectorOptimizer

selector = ".btn-primary >> nth=0"
analysis = SelectorOptimizer.analyze_selector(selector)
print(f"质量: {analysis['quality']}")
print(f"分数: {analysis['score']}")
print(f"问题: {analysis['issues']}")
print(f"建议: {analysis['suggestions']}")


示例2: 优化选择器
-----------------
original = "#container div.row button.submit >> nth=0"
optimized, reason = SelectorOptimizer.optimize_selector(original)
print(f"优化后: {optimized}")
print(f"原因: {reason}")


示例3: 使用智能定位器
---------------------
from framework.utils.locator_optimizer import SmartLocator

smart = SmartLocator(page)

# 方式1: 直接使用测试ID
locator = await smart.get_by_test_id("submit-button")
await locator.click()

# 方式2: 根据元素信息自动选择最佳定位器
element_info = {
    'text': '提交',
    'role': 'button',
    'aria_label': '提交表单',
    'data_testid': 'submit-button'
}
best_locator = await smart.find_best_locator(element_info)
if best_locator:
    await best_locator.click()


示例4: 在 BasePage 中使用
----------------------------
from framework.utils.locator_optimizer import SmartLocator

class BasePage:
    def __init__(self, page):
        self.page = page
        self.smart = SmartLocator(page)

    async def click_submit(self):
        locator = await self.smart.get_by_test_id("submit-button")
        await locator.click()

    async def fill_username(self, username: str):
        locator = await self.smart.get_by_placeholder("用户名")
        await locator.fill(username)
"""
