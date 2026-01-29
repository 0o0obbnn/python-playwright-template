"""滑块验证求解器"""

import asyncio
import json
from playwright.async_api import Page
from framework.verification.remote_captcha_service import RemoteCaptchaService
from framework.verification.base_solver import CaptchaResult
from framework.config.verification_config import verification_config
from framework.utils.logger import get_logger

logger = get_logger(__name__)


class SliderCaptchaSolver(RemoteCaptchaService):
    """
    滑块验证求解器

    流程：
    1. 获取背景图和滑块图
    2. 调用远程服务识别缺口位置
    3. 生成拟人化拖拽轨迹
    4. 执行拖拽操作
    5. 验证是否成功
    """

    async def solve_and_drag(
        self, page: Page, slider_selector: str, bg_selector: str, verify_selector: str | None = None
    ) -> bool:
        """
        识别并自动完成滑块验证

        Args:
            page: Playwright Page
            slider_selector: 滑块元素选择器
            bg_selector: 背景图选择器
            verify_selector: 验证成功后的元素选择器（可选）

        Returns:
            bool: 是否成功
        """
        logger.info("开始滑块验证识别")

        # 步骤 1: 识别缺口位置
        gap_position = await self._recognize_gap_position(page, bg_selector)

        if gap_position is None:
            logger.error("无法识别滑块缺口位置")
            return False

        logger.info(f"识别到缺口位置: {gap_position}")

        # 步骤 2: 生成拖拽轨迹
        track = self._generate_human_track(0, gap_position)

        # 步骤 3: 执行拖拽
        await self._execute_drag(page, slider_selector, track)

        # 步骤 4: 等待验证完成
        await asyncio.sleep(1)

        # 步骤 5: 验证是否成功
        if verify_selector:
            try:
                await page.wait_for_selector(verify_selector, timeout=3000)
                logger.info("滑块验证成功")
                return True
            except:
                logger.error("滑块验证失败")
                return False

        return True

    async def _recognize_gap_position(self, page: Page, bg_selector: str) -> int | None:
        """识别滑块缺口位置"""
        # 调用远程服务识别
        result = await self.solve({"type": "slider", "page": page, "selector": bg_selector})

        if not result.success:
            logger.error(f"缺口识别失败: {result.error}")
            return None

        # 假设返回的是 JSON 格式的坐标
        try:
            position_data = json.loads(result.result)
            val = position_data.get("x", position_data.get("gap_position"))
            return int(val) if val is not None else None
        except:
            # 如果返回的是纯数字
            try:
                return int(result.result)
            except:
                return None

    def _generate_human_track(
        self, start_x: int, target_x: int, steps: int | None = None, jitter: bool | None = None
    ) -> list[tuple[int, int]]:
        """
        生成拟人化拖拽轨迹

        Args:
            start_x: 起始 X 坐标
            target_x: 目标 X 坐标
            steps: 轨迹步数
            jitter: 是否添加随机抖动

        Returns:
            轨迹点列表 [(x, y), ...]
        """
        import random
        import math

        steps_val = steps or verification_config.SLIDER_TRACK_STEPS
        jitter_val = jitter if jitter is not None else verification_config.SLIDER_TRACK_JITTER

        track = []
        distance = target_x - start_x

        for step in range(steps_val):
            # 进度 0.0 -> 1.0
            progress = step / steps_val

            # 使用缓动函数模拟人类拖拽
            ease_progress = self._ease_in_out_cubic(progress)

            # 计算当前位置
            current_x = int(start_x + distance * ease_progress)

            # Y 轴随机抖动（模拟人类手抖）
            if jitter_val:
                y_jitter = random.randint(-2, 2)
            else:
                y_jitter = 0

            track.append((current_x, y_jitter))

        return track

    @staticmethod
    def _ease_in_out_cubic(t: float) -> float:
        """三次缓动函数"""
        return t < 0.5 and 4 * t * t * t or 1 - pow(-2 * t + 2, 3) / 2

    async def _execute_drag(
        self, page: Page, slider_selector: str, track: list[tuple[int, int]]
    ) -> None:
        """
        按照轨迹执行拖拽

        Args:
            page: Playwright Page
            slider_selector: 滑块选择器
            track: 轨迹点列表
        """
        slider = page.locator(slider_selector)

        # 获取滑块初始位置
        box = await slider.bounding_box()
        if not box:
            logger.error("无法获取滑块位置")
            return

        start_x = box["x"] + box["width"] // 2
        start_y = box["y"] + box["height"] // 2

        logger.info(f"滑块初始位置: ({start_x}, {start_y})")

        # 移动到起始位置并按下鼠标
        await page.mouse.move(start_x, start_y)
        await page.mouse.down()

        # 按轨迹移动
        for offset_x, offset_y in track:
            current_x = start_x + offset_x
            current_y = start_y + offset_y

            await page.mouse.move(current_x, current_y)

            # 模拟人类速度（略微随机延迟）
            await asyncio.sleep(0.008)

        # 释放鼠标
        await page.mouse.up()

        logger.info("拖拽完成")
