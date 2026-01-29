"""风险评估页面 Page Object"""

import re
import allure
from playwright.async_api import Page, Locator

from framework.pages.base_page import BasePage
from framework.utils.logger import get_logger

logger = get_logger(__name__)


class RiskAssessmentPage(BasePage):
    """风险评估页面对象"""
    
    # 菜单定位
    MENU_RISK_ASSESSMENT = 'li[role="menuitem"]:has-text("风险评估")'
    LINK_RISK_ASSESSMENT = 'a:has-text("风险评估")'
    
    # 搜索区
    SEARCH_YEAR_INPUT = 'input[placeholder="选择年"]'
    SEARCH_BUTTON = 'button:has-text("查 询")'
    FILL_BUTTON = 'button:has-text("填报")'
    
    # 表单通用定位
    # 注意：根据脚本，很多操作是在 row 中进行的
    SAVE_BUTTON = 'button:has-text("保 存")'
    SAVE_AND_SUBMIT_BUTTON = 'button:has-text("保存并提交")'
    
    def __init__(self, page: Page) -> None:
        super().__init__(page)
    
    @allure.step("进入风险评估模块")
    async def navigate_to_module(self) -> None:
        """从主页进入风险评估模块"""
        # 点击一级菜单
        # 脚本: page.get_by_role("menuitem", name="风险评估 ").locator("div").click()
        await self.click(self.MENU_RISK_ASSESSMENT)
        # 点击二级菜单
        await self.click(self.LINK_RISK_ASSESSMENT)
        await self.wait_for_load_state("networkidle")

    @allure.step("查询风险评估记录: {year}")
    async def search_record(self, year: str) -> None:
        """按年份查询"""
        await self.click(self.SEARCH_YEAR_INPUT)
        # 选择年份
        await self.click(f'a:has-text("{year}")') # 假设年份在下拉或弹窗中是 link 元素
        await self.click(self.SEARCH_BUTTON)
        await self.wait_for_load_state("networkidle")

    @allure.step("点击填报")
    async def start_fill_report(self) -> None:
        """点击填报按钮"""
        await self.click(self.FILL_BUTTON)
        await self.wait_for_load_state("networkidle")

    async def _get_row_control(self, row_name: str, placeholder: str = "请选择") -> Locator:
        """获取指定行中的输入控件"""
        # 模拟 page.get_by_role("row", name="...").get_by_placeholder("...")
        return self.page.get_by_role("row", name=row_name).get_by_placeholder(placeholder)

    @allure.step("在行 '{row_name}' 中选择 '{option}'")
    async def select_in_row(self, row_name: str, option: str) -> None:
        """在指定行进行下拉选择"""
        logger.info(f"行[{row_name}] 选择: {option}")
        try:
            # 1. 点击下拉框
            control = await self._get_row_control(row_name, "请选择")
            await control.click()
            
            # 2. 点击选项
            # 选项可能在 listitem 中，也可能在 list 中，脚本中多种情况都有
            # page.get_by_role("list").get_by_text("中央国资").click()
            # page.get_by_role("listitem").filter(has_text="直接控股").click()
            
            # 尝试通用的文本匹配点击
            # 优先查找可见的下拉列表中的选项
            await self.page.locator(f'li:has-text("{option}"), div[role="listitem"]:has-text("{option}")').first.click()
        except Exception as e:
            logger.error(f"选择失败: {e}")
            raise

    @allure.step("在行 '{row_name}' 中填写 '{value}'")
    async def fill_in_row(self, row_name: str, value: str, placeholder: str = "请填写") -> None:
        """在指定行填写文本/数字"""
        logger.info(f"行[{row_name}] 填写: {value}")
        control = await self._get_row_control(row_name, placeholder)
        await control.click()
        await control.fill(str(value))

    @allure.step("配置经营地域: {regions}")
    async def configure_regions(self, regions: list[str]) -> None:
        """配置复杂的地域选择 (Tree结构)"""
        # 脚本逻辑复杂，涉及到展开树和勾选
        # 这里简化处理，假设需要选择特定的省份
        # page.get_by_role("row", name="境内经营地域范围...")...
        
        row_name_pattern = re.compile(r"境内经营地域范围.*")
        
        # 1. 打开下拉
        control = self.page.get_by_role("row", name=row_name_pattern).get_by_placeholder("请选择").first
        await control.click()
        
        for region in regions:
            # 简单模拟点击文本，实际可能需要处理层级展开
            await self.page.click(f'text="{region}"')
        
        # 关闭下拉 (点击空白处或特定元素)
        await self.page.click("body", position={"x": 0, "y": 0})

    @allure.step("保存草稿")
    async def save_draft(self) -> None:
        """点击保存"""
        await self.click(self.SAVE_BUTTON)
        await self.wait_for_load_state("networkidle")

    @allure.step("保存并提交")
    async def save_and_submit(self) -> None:
        """点击保存并提交"""
        await self.click(self.SAVE_AND_SUBMIT_BUTTON)
        await self.wait_for_load_state("networkidle")
    
    @allure.step("完整填写风险评估表单")
    async def fill_full_form(self, data: dict) -> None:
        """根据数据字典填写完整表单"""
        # 基础信息
        if "beneficiary_owner" in data:
            await self.select_in_row("受益所有人", data["beneficiary_owner"])
        
        if "state_holding" in data:
            await self.select_in_row("是否为国资直接控股", data["state_holding"])
            
        # 财务数据
        if "net_asset_profit" in data:
            await self.fill_in_row("经营稳定性", data["net_asset_profit"])
            
        if "revenue_growth" in data:
            # 注意脚本中有多个同名字段，可能需要通过更精确的 row name 区分
            # 这里简化演示
            await self.fill_in_row("年营业收入增长率", data["revenue_growth"])
            
        # 客户数据
        if "customer_count" in data:
            await self.fill_in_row("客户总数", data["customer_count"])
            
        # 贷款数据
        if "loan_total" in data:
             await self.fill_in_row("贷款总额", data["loan_total"])

