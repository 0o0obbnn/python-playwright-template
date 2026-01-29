"""
HTML 源码分析实战示例

演示如何使用源码分析工具反推最佳元素定位
"""

import pytest
from playwright.async_api import Page
from framework.utils.source_analyzer import SourceCodeLocatorGenerator, HTMLSourceAnalyzer


# ============================================================================
# 示例1: 分析不同类型的按钮
# ============================================================================

def test_example_buttons():
    """示例：分析各种按钮的HTML"""

    generator = SourceCodeLocatorGenerator()

    print("="*60)
    print("  示例1: 不同类型的按钮分析")
    print("="*60)

    # 按钮1: 有 data-testid（最佳）
    print("\n✅ 按钮1: 有 data-testid")
    html1 = '<button data-testid="submit-button" class="btn-primary">提交</button>'
    print(f"HTML: {html1}")
    print(generator.generate_from_html(html1))

    # 按钮2: 有 aria-label
    print("\n✅ 按钮2: 有 aria-label")
    html2 = '<button aria-label="关闭对话框" class="close">×</button>'
    print(f"HTML: {html2}")
    print(generator.generate_from_html(html2))

    # 按钮3: 只有文本
    print("\n⚠️ 按钮3: 只有文本")
    html3 = '<button class="mt-4 p-4 bg-blue-500">点击这里</button>'
    print(f"HTML: {html3}")
    print(generator.generate_from_html(html3))

    # 按钮4: 动态ID
    print("\n❌ 按钮4: 动态ID")
    html4 = '<button id="btn-auto-gen-12345" class="btn">提交</button>'
    print(f"HTML: {html4}")
    print(generator.generate_from_html(html4))


# ============================================================================
# 示例2: 分析表单元素
# ============================================================================

def test_example_forms():
    """示例：分析表单元素"""

    generator = SourceCodeLocatorGenerator()

    print("\n" + "="*60)
    print("  示例2: 表单元素分析")
    print("="*60)

    # 输入框1: 完美
    print("\n✅ 输入框1: 有 data-testid 和 placeholder")
    html1 = '<input data-testid="username-input" type="text" placeholder="用户名" name="username" />'
    print(f"HTML: {html1}")
    print(generator.generate_from_html(html1))

    # 输入框2: 有 name 和 placeholder
    print("\n✅ 输入框2: 有 name 和 placeholder")
    html2 = '<input type="text" name="email" placeholder="请输入邮箱" />'
    print(f"HTML: {html2}")
    print(generator.generate_from_html(html2))

    # 输入框3: 只有动态ID
    print("\n❌ 输入框3: 只有动态ID")
    html3 = '<input id="field-auto-12345" type="text" class="form-control" />'
    print(f"HTML: {html3}")
    print(generator.generate_from_html(html3))

    # 选择框
    print("\n✅ 下拉选择框")
    html4 = '<select name="language" data-testid="language-select"><option>中文</option></select>'
    print(f"HTML: {html4}")
    print(generator.generate_from_html(html4))


# ============================================================================
# 示例3: 实际使用 - 从浏览器获取并分析
# ============================================================================

@pytest.mark.asyncio
async def test_analyze_from_browser(page: Page):
    """实际使用：从浏览器获取HTML并分析"""

    # 访问一个页面
    await page.goto("https://example.com")

    # 获取特定元素的 HTML
    button = page.locator("button").first
    html = await button.evaluate("el => el.outerHTML")

    print("\n" + "="*60)
    print("  从浏览器分析元素")
    print("="*60)
    print(f"获取的HTML: {html}")

    # 分析
    generator = SourceCodeLocatorGenerator()
    result = generator.generate_from_html(html)

    print(result)


# ============================================================================
# 示例4: 完整页面分析
# ============================================================================

def test_analyze_full_page():
    """示例：分析完整页面"""

    # 模拟一个页面的 HTML
    page_html = """
    <!DOCTYPE html>
    <html>
    <body>
        <form data-testid="login-form">
            <input
                data-testid="username-input"
                type="text"
                placeholder="用户名"
                name="username"
                class="form-control"
            />
            <input
                type="password"
                placeholder="密码"
                name="password"
                id="password-field-auto-12345"
                class="form-control"
            />
            <button
                data-testid="submit-button"
                class="btn btn-primary"
                type="submit"
            >
                登录
            </button>
            <a href="/forgot-password" class="link">忘记密码?</a>
        </form>
    </body>
    </html>
    """

    analyzer = HTMLSourceAnalyzer()
    report = analyzer.analyze_page_source(page_html)

    print("\n" + "="*60)
    print("  完整页面分析报告")
    print("="*60)

    print(f"\n📊 总体统计:")
    print(f"  总交互元素: {report['total_elements']}")
    print(f"  data-testid 覆盖率: {report['statistics']['testid_coverage']}%")
    print(f"  平均置信度: {report['statistics']['average_confidence']}")

    print(f"\n📈 质量分布:")
    for quality, count in report['statistics']['quality_distribution'].items():
        print(f"  {quality.upper()}: {count}")

    print(f"\n💡 改进建议:")
    for rec in report['recommendations']:
        print(f"  {rec}")

    print(f"\n🔍 元素详情:")
    for i, analysis in enumerate(report['analyses'], 1):
        print(f"\n{i}. <{analysis.tag}> - {analysis.quality.value}")
        print(f"   推荐: {analysis.recommended_code[:70]}")
        if analysis.attributes:
            attrs = ', '.join([f"{k}={v[:20]}" for k, v in list(analysis.attributes.items())[:3]])
            print(f"   属性: {attrs}")


# ============================================================================
# 示例5: 对比分析 - 优化前后
# ============================================================================

def test_comparison_before_after():
    """示例：对比优化前后的定位器"""

    generator = SourceCodeLocatorGenerator()

    print("\n" + "="*60)
    print("  对比分析: 优化前后")
    print("="*60)

    html = '<button id="btn-12345" class="mt-4 btn-primary">提交</button>'

    print(f"\nHTML: {html}")

    print("\n❌ 优化前 (codegen可能生成):")
    print("await page.click('#btn-12345')  # 动态ID，不稳定")
    print("await page.click('.btn-primary')  # 样式类，可能变化")
    print("await page.click('form button')  # 过于宽泛")

    print("\n✅ 优化后 (工具推荐):")
    result = generator.generate_from_html(html)
    print(result)


# ============================================================================
# 示例6: 与开发协作
# ============================================================================

def test_generate_recommendation_for_dev():
    """示例：为开发团队生成改进建议"""

    page_html = """
    <form>
        <input type="text" name="username" class="form-control" />
        <input type="password" name="password" class="form-control" />
        <button class="btn btn-primary" type="submit">登录</button>
    </form>
    """

    analyzer = HTMLSourceAnalyzer()
    report = analyzer.analyze_page_source(page_html)

    print("\n" + "="*60)
    print("  给开发团队的改进建议")
    print("="*60)

    print(f"\n📊 当前状态:")
    print(f"  data-testid 覆盖率: {report['statistics']['testid_coverage']}%")
    print(f"  平均置信度: {report['statistics']['average_confidence']}")

    print(f"\n💡 建议添加 data-testid:")

    print("\n```html")
    print("<!-- 改进后 -->")
    print('<form data-testid="login-form">')
    print('  <input')
    print('    data-testid="username-input"')
    print('    type="text"')
    print('    name="username"')
    print('    placeholder="用户名"')
    print('  />')
    print('  <input')
    print('    data-testid="password-input"')
    print('    type="password"')
    print('    name="password"')
    print('    placeholder="密码"')
    print('  />')
    print('  <button')
    print('    data-testid="login-button"')
    print('    type="submit"')
    print('  >')
    print('    登录')
    print('  </button>')
    print('</form>')
    print("```")

    print("\n✅ 改进后的预期效果:")
    print("  - data-testid 覆盖率: 100%")
    print("  - 平均置信度: 1.0")
    print("  - 测试稳定性: 显著提升")


# ============================================================================
# 运行示例
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("  HTML 源码分析示例")
    print("="*60)

    # 运行各种示例
    test_example_buttons()
    test_example_forms()
    test_analyze_full_page()
    test_comparison_before_after()
    test_generate_recommendation_for_dev()

    print("\n" + "="*60)
    print("  提示：运行 pytest 查看更多示例")
    print("  pytest tests/examples/test_source_analysis.py -v -s")
    print("="*60)
