"""本地 OCR 验证码识别服务"""

from __future__ import annotations

import base64
import io
from typing import Optional, Union, Tuple, Dict, Any

import ddddocr
import numpy as np
from PIL import Image

from framework.verification.base_solver import BaseCaptchaSolver, CaptchaResult
from framework.utils.logger import get_logger

logger = get_logger(__name__)


class LocalOCRSolver(BaseCaptchaSolver):
    """
    本地 OCR 验证码求解器

    使用 ddddocr 进行本地 OCR 识别。
    整合了多源图像输入支持、图像预处理和健壮的错误处理。
    """

    def __init__(self, ocr_type: str = "common", show_log: bool = False):
        """
        初始化本地 OCR 求解器

        Args:
            ocr_type: OCR 类型
                - "common": 通用验证码识别
                - "old": 旧版验证码识别 (ddddocr behavior)
            show_log: 是否显示 ddddocr 内部日志
        """
        self.ocr_type = ocr_type
        self.show_log = show_log

        logger.info(f"初始化本地 OCR 求解器: type={ocr_type}")

        try:
            # ddddocr 初始化
            # 注意: ddddocr 实例化通常比较快，但在高并发下可能需要单例模式
            self.ocr = ddddocr.DdddOcr()
            logger.info("OCR 求解器初始化成功")

        except Exception as e:
            logger.error(f"OCR 求解器初始化失败: {e}")
            raise

    def is_supported(self, captcha_type: str) -> bool:
        """检查是否支持该类型"""
        return captcha_type == "image"

    async def solve(self, captcha_info: dict) -> CaptchaResult:
        """
        识别验证码

        Args:
            captcha_info: 验证码信息字典
                - type: 必须为 "image"
                - image: 输入图像 (bytes, base64 str, or PIL.Image)
                - page: Playwright Page 对象 (可选, 用于截图)
                - selector: 元素选择器 (可选, 配合 page 使用)
                - preprocessing: 预处理配置字典 (可选)

        Returns:
            CaptchaResult: 识别结果
        """
        captcha_type = captcha_info.get("type")

        if captcha_type != "image":
            return CaptchaResult(
                success=False,
                result="",
                error=f"不支持的验证码类型: {captcha_type}",
            )

        try:
            # 1. 获取统一的 PIL Image 对象
            image = await self._get_image(captcha_info)

            # 2. 图像预处理
            preprocessing_config = captcha_info.get("preprocessing", {})
            preprocessed_image = self._preprocess_image(image, preprocessing_config)

            # 3. OCR 识别
            result_text = self._ocr_recognize(preprocessed_image)

            # 4. 结果后处理
            final_text = self._postprocess(result_text)

            logger.info(f"OCR 识别完成: {final_text}")

            return CaptchaResult(
                success=True,
                result=final_text,
                metadata={
                    "solver": "ddddocr",
                    "ocr_type": self.ocr_type,
                    "preprocessing": preprocessing_config,
                },
            )

        except Exception as e:
            logger.error(f"OCR 识别流程异常: {e}")
            return CaptchaResult(success=False, result="", error=str(e))

    async def _get_image(self, captcha_info: dict) -> Image.Image:
        """
        从多种输入源获取标准 PIL Image 对象
        """
        # 1. 直接提供 PIL Image
        if "image" in captcha_info and isinstance(captcha_info["image"], Image.Image):
            return captcha_info["image"]

        # 2. 截图方式 (Page + Selector)
        if "page" in captcha_info and "selector" in captcha_info:
            page = captcha_info["page"]
            selector = captcha_info["selector"]
            # 隐式等待元素可见
            element = page.locator(selector).first
            image_bytes = await element.screenshot()
            return Image.open(io.BytesIO(image_bytes))

        # 3. Base64 字符串
        if "image" in captcha_info and isinstance(captcha_info["image"], str):
            try:
                image_bytes = base64.b64decode(captcha_info["image"])
                return Image.open(io.BytesIO(image_bytes))
            except Exception as e:
                raise ValueError(f"Base64 解码失败: {e}")

        # 4. Bytes 二进制数据
        if "image" in captcha_info and isinstance(captcha_info["image"], bytes):
            return Image.open(io.BytesIO(captcha_info["image"]))

        raise ValueError("无法获取验证码图片：未提供有效的 image 数据或 page/selector 组合")

    def _preprocess_image(self, image: Image.Image, config: Dict[str, Any]) -> Image.Image:
        """
        图像预处理管道

        Args:
            image: 原始 PIL Image
            config: 配置项
                - resize: (width, height)
                - grayscale: bool
                - binarize: bool (threshold 默认 127)

        Returns:
            处理后的 PIL Image
        """
        # 避免修改原图
        img = image.copy()

        # Resize
        if "resize" in config:
            target_size = config["resize"]
            if (
                isinstance(target_size, (tuple, list))
                and len(target_size) == 2
                and all(isinstance(x, int) for x in target_size)
            ):
                img = img.resize(target_size, Image.Resampling.LANCZOS)

        # Grayscale
        if config.get("grayscale", False):
            img = img.convert("L")

        # Binarize (二值化)
        if config.get("binarize", False):
            # 确保先转为灰度
            if img.mode != "L":
                img = img.convert("L")
            threshold = config.get("threshold", 127)
            img = img.point(lambda x: 255 if x > threshold else 0, "1")

        return img

    def _ocr_recognize(self, image: Image.Image) -> str:
        """执行核心识别逻辑"""
        try:
            # ddddocr 最好接收 bytes 或 image path。
            # 这里我们将 PIL Image 转为 bytes，这是最通用的内存操作方式。
            img_byte_arr = io.BytesIO()
            # 保存为 PNG 以保留无损质量，避免 JPEG 压缩噪点
            image.save(img_byte_arr, format="PNG")
            img_bytes = img_byte_arr.getvalue()

            res = self.ocr.classification(img_bytes)

            if isinstance(res, str):
                return res
            # 处理可能的字典返回 (取决于 ddddocr 版本/模式)
            if isinstance(res, dict) and "text" in res:
                return str(res["text"])
            return str(res)

        except Exception as e:
            logger.error(f"ddddocr 内部错误: {e}")
            raise

    def _postprocess(self, text: str) -> str:
        """结果清洗"""
        if not text:
            return ""

        # 基础清洗
        text = text.strip()
        text = text.replace(" ", "").replace("\n", "").replace("\t", "")

        # 只保留字母和数字
        filtered = "".join(c for c in text if c.isalnum())

        return filtered.upper()
