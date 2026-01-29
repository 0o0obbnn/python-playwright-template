#!/usr/bin/env python3
"""
HTML 源码分析命令行工具

从页面源码反推最佳元素定位策略

使用方法:
    # 分析单个 HTML 元素
    python scripts/analyze_html.py '<button data-testid="submit">提交</button>'

    # 分析 HTML 文件
    python scripts/analyze_html.py page.html

    # 从 URL 分析
    python scripts/analyze_html.py --url https://example.com

    # 在浏览器中实时分析页面
    python scripts/analyze_html.py --browser --selector "button"
"""

import sys
import argparse
from pathlib import Path
from framework.utils.source_analyzer import SourceCodeLocatorGenerator, HTMLSourceAnalyzer


def analyze_element(html: str):
    """分析单个 HTML 元素"""
    generator = SourceCodeLocatorGenerator()
    code = generator.generate_from_html(html)
    print(code)
    print("\n" + "="*60)
    print("📝 复制上面的代码到你的测试文件中")


def analyze_file(filepath: str):
    """分析 HTML 文件"""
    with open(filepath, 'r', encoding='utf-8') as f:
        html_source = f.read()

    analyzer = HTMLSourceAnalyzer()
    report = analyzer.analyze_page_source(html_source)

    print("="*60)
    print("  HTML 页面分析报告")
    print("="*60)

    print(f"\n📊 总体统计:")
    print(f"  总元素数: {report['total_elements']}")
    print(f"  data-testid 覆盖率: {report['statistics']['testid_coverage']}%")
    print(f"  平均置信度: {report['statistics']['average_confidence']}")

    print(f"\n📈 质量分布:")
    for quality, count in report['statistics']['quality_distribution'].items():
        percentage = count / report['total_elements'] * 100
        bar = '█' * int(percentage / 5)
        print(f"  {quality.upper():12} {bar} {count} ({percentage:.1f}%)")

    print(f"\n💡 改进建议:")
    for rec in report['recommendations']:
        print(f"  {rec}")

    # 显示前10个元素的分析
    print(f"\n🔍 元素详情 (前{min(10, len(report['analyses']))}个):")
    for i, analysis in enumerate(report['analyses'][:10], 1):
        print(f"\n{i}. <{analysis.tag}> - {analysis.quality.value.upper()}")
        if analysis.text:
            print(f"   文本: {analysis.text[:50]}")
        print(f"   推荐: {analysis.recommended_code[:80]}")

        if analysis.attributes:
            attrs_str = ', '.join([f"{k}={v}" for k, v in list(analysis.attributes.items())[:3]])
            print(f"   属性: {attrs_str}")


def analyze_from_url(url: str):
    """从 URL 分析页面"""
    try:
        import requests
        response = requests.get(url, timeout=10)
        html_source = response.text

        # 保存到临时文件
        temp_file = Path("temp_page_source.html")
        temp_file.write_text(html_source, encoding='utf-8')

        print(f"✅ 已获取页面: {url}")
        print(f"💾 已保存到: {temp_file}")
        print()

        analyze_file(str(temp_file))

        # 清理
        # temp_file.unlink()

    except ImportError:
        print("❌ 需要安装 requests 库:")
        print("   pip install requests")
    except Exception as e:
        print(f"❌ 获取页面失败: {e}")


def analyze_in_browser(url: str, selector: str = ""):
    """在浏览器中实时分析"""
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()

            print(f"🌐 正在访问: {url}")
            page.goto(url, wait_until="domcontentloaded")

            if selector:
                # 分析特定元素
                print(f"\n🔍 分析元素: {selector}")
                element = page.locator(selector).first
                html = element.evaluate("el => el.outerHTML")
                analyze_element(html)
            else:
                # 分析整个页面
                html_source = page.content()
                analyzer = HTMLSourceAnalyzer()
                report = analyzer.analyze_page_source(html_source)

                print(f"\n📊 页面分析结果:")
                print(f"  总元素数: {report['total_elements']}")
                print(f"  test-id 覆盖率: {report['statistics']['testid_coverage']}%")

                print(f"\n💡 建议:")
                for rec in report['recommendations']:
                    print(f"  {rec}")

            print("\n按 Enter 关闭浏览器...")
            input()
            browser.close()

    except ImportError:
        print("❌ 需要安装 playwright:")
        print("   pip install playwright")
        print("   playwright install chromium")
    except Exception as e:
        print(f"❌ 浏览器分析失败: {e}")


def interactive_mode():
    """交互式分析模式"""
    generator = SourceCodeLocatorGenerator()

    print("="*60)
    print("  HTML 源码分析工具 - 交互模式")
    print("="*60)
    print("\n输入 HTML 元素（按 Ctrl+C 退出）:\n")

    try:
        while True:
            html = input("HTML> ").strip()
            if not html:
                continue

            print()
            analyze_element(html)
            print("\n" + "-"*60 + "\n")

    except KeyboardInterrupt:
        print("\n\n👋 再见！")


def main():
    parser = argparse.ArgumentParser(
        description='HTML 源码分析工具 - 反推最佳元素定位策略',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 分析单个元素
  python scripts/analyze_html.py '<button class="btn">点击</button>'

  # 分析 HTML 文件
  python scripts/analyze_html.py page.html

  # 分析 URL
  python scripts/analyze_html.py --url https://example.com

  # 在浏览器中分析
  python scripts/analyze_html.py --browser https://example.com

  # 分析特定元素
  python scripts/analyze_html.py --browser https://example.com --selector "#submit-btn"

  # 交互模式
  python scripts/analyze_html.py --interactive
        """
    )

    parser.add_argument('input', nargs='?', help='HTML 字符串或文件路径')
    parser.add_argument('--url', help='分析指定 URL 的页面')
    parser.add_argument('--browser', action='store_true', help='使用浏览器实时分析')
    parser.add_argument('--selector', help='要分析的选择器（配合 --browser 使用）')
    parser.add_argument('--interactive', '-i', action='store_true', help='交互式分析模式')

    args = parser.parse_args()

    # 交互模式
    if args.interactive:
        interactive_mode()
        return

    # URL 分析
    if args.url:
        if args.browser:
            analyze_in_browser(args.url, args.selector)
        else:
            analyze_from_url(args.url)
        return

    # 文件分析
    if args.input:
        input_path = Path(args.input)

        if input_path.exists():
            # 是文件
            if input_path.suffix == '.html':
                analyze_file(str(input_path))
            else:
                print(f"❌ 不支持的文件类型: {input_path.suffix}")
        else:
            # 当作 HTML 字符串处理
            analyze_element(args.input)
        return

    # 没有参数，显示帮助
    parser.print_help()


if __name__ == "__main__":
    main()
