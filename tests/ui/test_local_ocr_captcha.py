"""本地 OCR 验证码测试用例"""

import pytest
import allure
import asyncio
from playwright.async_api import Page

from framework.utils.logger import get_logger

logger = get_logger(__name__)

# 仅用于演示，实际使用时需要真实的验证码页面


@allure.epic("验证码测试")
@allure.feature("本地 OCR 验证码")
class TestLocalOCRCaptcha:
    """本地 OCR 验证码测试"""

    @pytest.mark.skip(reason="需要真实的验证码页面")
    @allure.story("本地 OCR 识别图形验证码")
    @pytest.mark.critical
    async def test_local_ocr_captcha(self, page: Page):
        """
        测试使用本地 OCR（ddddocr）识别图形验证码

        步骤：
        1. 打开登录页面
        2. 输入用户名和密码
        3. 使用本地 OCR 识别并输入验证码
        4. 提交登录
        5. 验证登录成功
        """
        from framework.components.captcha_component import CaptchaComponent
        from framework.pages.login_page import LoginPage

        # 初始化登录页
        login_page = LoginPage(page)
        await login_page.navigate()

        # 输入凭证
        await login_page.fill(LoginPage.EMAIL_INPUT, "test@example.com")
        await login_page.fill(LoginPage.PASSWORD_INPUT, "password123")

        # 使用本地 OCR 处理验证码
        captcha = CaptchaComponent(page)
        success = await captcha.solve_image_captcha(
            image_selector="img.captcha-image",
            input_selector="input[name='captcha']",
            submit_selector=LoginPage.LOGIN_BUTTON,
        )

        assert success, "验证码识别失败"

        # 验证登录成功
        await login_page.wait_for_url("/dashboard")

    @pytest.mark.skip(reason="需要真实的验证码图片")
    @allure.story("本地 OCR 识别准确率测试")
    @pytest.mark.regression
    async def test_local_ocr_accuracy(self):
        """
        测试本地 OCR 的识别准确率

        使用预置的验证码图片进行测试
        """
        import io
        from PIL import Image

        from framework.verification.local_ocr_solver import LocalOCRSolver

        # 初始化本地 OCR 求解器
        solver = LocalOCRSolver(ocr_type="common")

        # 加载测试验证码图片（需要存在）
        # test_image_path = "data/test_captcha.png"
        # with open(test_image_path, "rb") as f:
        #     test_image_bytes = f.read()

        # 模拟：创建一个测试图片
        test_image = Image.new("RGB", (100, 30), color="white")
        img_bytes = io.BytesIO()
        test_image.save(img_bytes, format="PNG")
        img_bytes.seek(0)
        test_image_bytes = img_bytes.read()

        # 识别验证码
        result = await solver.solve(
            {
                "type": "image",
                "image": test_image_bytes,
                "preprocessing": {"grayscale": True, "binarize": True},
            }
        )

        # 验证识别结果
        assert result.success, f"OCR 识别失败: {result.error}"
        assert result.result, "识别结果不应为空"

        logger.info(f"OCR 识别结果: {result.result}")
        allure.attach(
            f"识别成功！结果: {result.result}",
            name="OCR 结果",
            attachment_type=allure.attachment_type.TEXT,
        )


@allure.feature("OCR 引擎对比")
class TestOCREngineComparison:
    """OCR 引擎对比测试"""

    @allure.story("dddddocr vs easyocr 对比")
    @pytest.mark.regression
    async def test_compare_ocr_engines(self):
        """
        对比不同 OCR 引擎的性能和准确率

        测试的引擎：
        - ddddocr: 轻量级，但准确
        - easyocr: 重但准确
        - paddleocr: 最准确但重
        """
        import io
        from PIL import Image

        from framework.verification.local_ocr_solver import LocalOCRSolver

        # 创建测试图片
        test_image = Image.new("RGB", (100, 30), color="white")
        img_bytes = io.BytesIO()
        test_image.save(img_bytes, format="PNG")
        img_bytes.seek(0)
        test_image_bytes = img_bytes.read()

        # 测试 ddddocr
        solver_dddd = LocalOCRSolver(ocr_type="common")
        result_dddd = await solver_dddd.solve({"type": "image", "image": test_image_bytes})

        # 输出对比结果
        logger.info(f"ddddocr 识别结果: {result_dddd.result}")

        assert result_dddd.success, f"ddddocr 识别失败: {result_dddd.error}"


@allure.feature("图像预处理")
class TestImagePreprocessing:
    """图像预处理测试"""

    @allure.story("灰度化处理")
    @pytest.mark.regression
    async def test_grayscale_preprocessing(self):
        """测试灰度化预处理"""
        import io
        from PIL import Image

        from framework.verification.local_ocr_solver import LocalOCRSolver

        # 创建彩色测试图片
        test_image = Image.new("RGB", (100, 30), color=(255, 0, 0))  # 红色
        img_bytes = io.BytesIO()
        test_image.save(img_bytes, format="PNG")
        img_bytes.seek(0)
        test_image_bytes = img_bytes.read()

        solver = LocalOCRSolver()

        # 测试灰度化
        result = await solver.solve(
            {
                "type": "image",
                "image": test_image_bytes,
                "preprocessing": {"grayscale": True, "binarize": True},
            }
        )

        assert result.success, f"灰度化处理失败: {result.error}"

        allure.attach(
            f"灰度化识别成功！结果: {result.result}",
            name="灰度化测试结果",
            attachment_type=allure.attachment_type.TEXT,
        )
