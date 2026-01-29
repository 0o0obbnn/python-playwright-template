"""数据Fixtures - 提供测试数据"""

from __future__ import annotations

from framework.utils.data_generator import DataGenerator
from framework.config.settings import config


async def test_user() -> dict:
    """获取测试用户数据"""
    return {
        "email": config.TEST_USER_EMAIL,
        "password": config.TEST_USER_PASSWORD,
        "username": config.TEST_USER_EMAIL.split("@")[0],
    }


async def admin_user() -> dict:
    """获取管理员用户数据"""
    return {
        "email": config.ADMIN_EMAIL,
        "password": config.ADMIN_PASSWORD,
        "username": config.ADMIN_EMAIL.split("@")[0],
    }


async def random_user() -> dict:
    """生成随机用户数据"""
    generator = DataGenerator()
    return {
        "email": generator.email(),
        "password": generator.password(),
        "username": generator.username(),
        "first_name": generator.first_name(),
        "last_name": generator.last_name(),
    }


async def test_user_list(count: int = 5) -> list[dict]:
    """生成多个随机用户"""
    return [await random_user() for _ in range(count)]
