"""验证码模块"""

from framework.verification.base_solver import BaseCaptchaSolver, CaptchaResult
from framework.verification.remote_captcha_service import RemoteCaptchaService
from framework.verification.local_ocr_solver import LocalOCRSolver
from framework.verification.image_captcha_solver import ImageCaptchaSolver
from framework.verification.slider_captcha_solver import SliderCaptchaSolver

__all__ = [
    "BaseCaptchaSolver",
    "CaptchaResult",
    "RemoteCaptchaService",
    "LocalOCRSolver",
    "ImageCaptchaSolver",
    "SliderCaptchaSolver",
]
