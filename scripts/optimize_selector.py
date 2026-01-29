#!/usr/bin/env python3
"""
选择器优化脚本 - 自动优化 codegen 生成的代码

使用方法:
    python scripts/optimize_selector.py "原始选择器"
"""

import sys
import re
from typing import Tuple, List


def optimize_selector(selector: str) -> Tuple[str, List[str]]:
    """
    优化选择器

    Args:
        selector: 原始选择器

    Returns:
        (优化后的选择器, 应用的优化列表)
    """
    optimizations = []
    result = selector.strip()

    # 1. 移除 nth= 索引
    if '>>' in result and 'nth=' in result:
        result = re.sub(r'\s*>>\s*nth=\d+', '', result)
        optimizations.append("移除不稳定的 nth= 索引")

    # 2. 简化选择器路径
    if result.count('>') > 3:
        # 建议使用 test-id
        optimizations.append("选择器嵌套过深，建议添加 data-testid")

    # 3. 检测动态ID
    if re.match(r'#.*\d{4,}', result):
        optimizations.append("检测到可能的动态ID，建议使用 data-testid")

    # 4. 检测纯样式类
    if re.match(r'^\.[a-z]{2}(-[a-z]{2,}){2,}$', result):
        optimizations.append("检测到纯样式类，建议使用语义化类或 data-testid")

    return result, optimizations


def suggest_better_locator(selector: str, element_type: str = "") -> str:
    """
    建议更好的定位器

    Args:
        selector: 原始选择器
        element_type: 元素类型 (button, input, link, etc.)

    Returns:
        建议的定位器代码
    """
    # 如果已经包含 data-testid，直接返回
    if 'data-testid' in selector:
        return f"await page.click('{selector}')"

    # 根据元素类型提供建议
    suggestions = {
        'button': [
            "# 使用 data-testid (最佳)",
            "await page.click('[data-testid=\\\'submit-button\\\'']')",
            "",
            "# 或使用 role",
            "await page.get_by_role('button', name='提交').click()",
        ],
        'input': [
            "# 使用 data-testid (最佳)",
            "await page.fill('[data-testid=\\\'username-input\\\'']', 'value')",
            "",
            "# 或使用 label",
            "await page.get_by_label('用户名').fill('value')",
            "",
            "# 或使用 placeholder",
            "await page.get_by_placeholder('请输入用户名').fill('value')",
        ],
        'link': [
            "# 使用 data-testid (最佳)",
            "await page.click('[data-testid=\\\'home-link\\\'']')",
            "",
            "# 或使用 role",
            "await page.get_by_role('link', name='首页').click()",
        ],
    }

    if element_type in suggestions:
        return '\n'.join(suggestions[element_type])

    # 默认建议
    return f"""# 建议添加 data-testid 并使用:
await page.click('[data-testid=\\\'element-id\\\'']')

# 或根据实际情况使用:
# await page.get_by_role('button', name='xxx').click()
# await page.get_by_label('xxx').fill('value')
# await page.get_by_text('xxx', exact=True).click()
"""


def analyze_codegen_code(code: str) -> str:
    """
    分析 codegen 生成的代码并提供改进建议

    Args:
        code: codegen 生成的代码

    Returns:
        改进后的代码
    """
    lines = []
    suggestions = []

    for line in code.split('\n'):
        optimized, opts = optimize_selector(line)
        if opts:
            suggestions.extend(opts)
        lines.append(optimized)

    result = '\n'.join(lines)

    if suggestions:
        result = "\n".join([
            "# 优化建议:",
            "\n".join([f"# - {s}" for s in suggestions]),
            "",
            result
        ])

    return result


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print(__doc__)
        print("\n示例:")
        print("  python scripts/optimize_selector.py '.btn-primary >> nth=0'")
        print("\n或分析完整代码:")
        print("  cat test_file.py | python scripts/optimize_selector.py -")
        sys.exit(1)

    if sys.argv[1] == '-':
        # 从 stdin 读取
        code = sys.stdin.read()
        print(analyze_codegen_code(code))
    else:
        # 优化单个选择器
        selector = sys.argv[1]
        optimized, opts = optimize_selector(selector)

        print(f"原始选择器: {selector}")
        print(f"优化后选择器: {optimized}")

        if opts:
            print("\n应用的优化:")
            for opt in opts:
                print(f"  - {opt}")

        print("\n建议的替代方案:")
        print(suggest_better_locator(selector))


if __name__ == "__main__":
    main()
