"""环境管理模块 - 处理不同环境的特定配置"""

from __future__ import annotations

from typing import Dict, Any

from framework.config.settings import Environment, config


class EnvironmentConfig:
    """环境特定配置管理"""
    
    _ENV_CONFIGS: Dict[Environment, Dict[str, Any]] = {
        Environment.DEV: {
            "headless": False,
            "slow_mo": 500,
            "default_timeout": 60000,
            "log_level": "DEBUG",
        },
        Environment.TEST: {
            "headless": True,
            "slow_mo": 0,
            "default_timeout": 30000,
            "log_level": "INFO",
        },
        Environment.STAGING: {
            "headless": True,
            "slow_mo": 0,
            "default_timeout": 30000,
            "log_level": "INFO",
        },
        Environment.PROD: {
            "headless": True,
            "slow_mo": 0,
            "default_timeout": 30000,
            "max_retries": 0,
            "log_level": "WARNING",
        },
    }
    
    @classmethod
    def get_config(cls, env: Environment | None = None) -> Dict[str, Any]:
        """获取环境配置"""
        env = env or config.ENVIRONMENT
        return cls._ENV_CONFIGS.get(env, cls._ENV_CONFIGS[Environment.TEST])
    
    @classmethod
    def is_ci_environment(cls) -> bool:
        """检查是否在CI环境"""
        return config.IS_CI
    
    @classmethod
    def is_headless(cls, env: Environment | None = None) -> bool:
        """检查是否应该无头运行"""
        env_config = cls.get_config(env)
        return env_config.get("headless", True)
    
    @classmethod
    def get_slow_mo(cls, env: Environment | None = None) -> int:
        """获取慢速模式延迟"""
        env_config = cls.get_config(env)
        return env_config.get("slow_mo", 0)
    
    @classmethod
    def get_timeout(cls, env: Environment | None = None) -> int:
        """获取超时时间"""
        env_config = cls.get_config(env)
        return env_config.get("default_timeout", 30000)


# 创建全局环境配置实例
env_config = EnvironmentConfig()
