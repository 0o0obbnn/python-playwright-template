#!/usr/bin/env python3
"""
优化的 Playwright Codegen 生成脚本

替代 playwright codegen，生成更稳定的测试代码

使用方法:
    python scripts/gen_test_with_optimized_locators.py

或在运行 codegen 时使用此脚本后处理生成的代码
"""

import sys
import re
from pathlib import Path


class CodeGeneratorOptimizer:
    """代码生成优化器"""

    def __init__(self):
        self.replacements = [
            # 移除 nth= 选择器
            (r'\s*>>\s*nth=\d+\s*', '', '移除不稳定的 nth= 索引'),

            # 简化选择器
            (r'\.css-[\w-]+', '', '移除 Tailwind/CSS Modules 类名'),

            # 替换 get_by_text 为更稳定的方式（如果可能）
            (r"page\.get_by_text\('([^']+)'\)", r"page.get_by_role('button', name='\1')", "使用role定位"),

            # 添加数据测试属性建议
            (r'page\.click\("([^"]+)"\)',
             r'page.click("[data-testid=\\\'MISSING_TEST_ID\\\'"]  # TODO: 添加 data-testid\n        # 原选择器: \1',
             "建议添加 data-testid"),
        ]

    def optimize_code(self, code: str) -> str:
        """优化生成的代码"""
        optimized = code
        changes = []

        for pattern, replacement, reason in self.replacements:
            if re.search(pattern, optimized):
                optimized = re.sub(pattern, replacement, optimized)
                changes.append(reason)

        # 添加注释说明
        if changes:
            header = "# 注意: 此代码已自动优化\n"
            for change in changes:
                header += f"# - {change}\n"
            optimized = header + "\n" + optimized

        return optimized

    def add_test_id_suggestions(self, html_content: str) -> list:
        """分析HTML并建议添加 test-id"""
        suggestions = []

        # 找到交互元素但没有 data-testid 的
        interactive_elements = re.findall(
            r'<(button|input|a|select)[^>]*(?<!data-testid)[^>]*>',
            html_content,
            re.IGNORECASE
        )

        for elem in interactive_elements:
            # 提取关键属性
            attrs = re.findall(r'(\w+)=["\']([^"\']*)["\']', elem, re.IGNORECASE)
            attr_dict = dict(attrs)

            # 生成建议
            if 'aria-label' in attr_dict:
                test_id = attr_dict['aria-label'].lower().replace(' ', '-')
                suggestions.append({
                    'element': elem[0],
                    'aria_label': attr_dict.get('aria-label', ''),
                    'suggested_test_id': test_id,
                    'code': f'data-testid="{test_id}"'
                })

        return suggestions


def main():
    """主函数"""
    print("="*60)
    print("  Playwright Codegen 优化建议")
    print("="*60)

    print("""
使用建议:

1. 🎯 运行 codegen 时记录步骤
   playwright codegen https://your-site.com --target=python

2. 📝 查看生成的代码，应用以下优化:

   ❌ 避免:
   - page.click(".btn-primary >> nth=0")
   - page.click("#auto-gen-id-12345")
   - page.locator("div > div > div > button")

   ✅ 推荐:
   - page.get_by_role("button", name="提交").click()
   - page.click("[data-testid='submit-button']")
   - page.get_by_label("用户名").fill("test")

3. 🔧 如果没有测试属性，建议开发团队添加:

   // 在按钮上添加
   <button data-testid="submit-button">提交</button>

   // 在输入框上添加
   <input data-testid="username-input" placeholder="用户名" />

   // 在链接上添加
   <a href="/dashboard" data-testid="dashboard-link">仪表盘</a>

4. 📚 使用框架提供的工具:

   from framework.utils.locator_optimizer import (
       SelectorOptimizer,
       SmartLocator
   )

   # 分析选择器质量
   analysis = SelectorOptimizer.analyze_selector(your_selector)
   print(analysis)

   # 使用智能定位器
   smart = SmartLocator(page)
   locator = await smart.get_by_test_id("submit-button")
   await locator.click()

5. 🚀 生成测试的最佳实践:

   import pytest
   from playwright.async_api import Page

   @pytest.mark.asyncio
   async def test_login(page: Page):
       # ✅ 使用稳定的定位器
       await page.goto("/login")

       # 使用 test-id (最佳)
       await page.fill("[data-testid='username']", "testuser")
       await page.fill("[data-testid='password']", "password")

       # 或使用 label (次优)
       await page.get_by_label("用户名").fill("testuser")

       # 或使用 role + name (次优)
       await page.get_by_role("button", name="登录").click()

       # ❌ 避免
       # await page.click(".btn >> nth=0")
       # await page.click("#random-id-123")

6. 🎨 在页面对象中使用:

   from framework.pages.base_page import BasePage

   class LoginPage(BasePage):
       # 定义测试ID常量
       USERNAME_INPUT = "[data-testid='username-input']"
       PASSWORD_INPUT = "[data-testid='password-input']"
       LOGIN_BUTTON = "[data-testid='login-button']"

       async def login(self, username: str, password: str):
           await self.fill(self.USERNAME_INPUT, username)
           await self.fill(self.PASSWORD_INPUT, password)
           await self.click(self.LOGIN_BUTTON)
""")

    print("\n" + "="*60)
    print("  需要帮助？运行: python -m pytest tests/ --help")
    print("="*60)


if __name__ == "__main__":
    main()
