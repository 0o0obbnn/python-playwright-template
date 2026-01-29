"""API客户端 - 用于API测试"""

from __future__ import annotations

from typing import Any, Optional, Dict

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry as UrllibRetry

from framework.config.settings import config
from framework.utils.logger import get_logger

logger = get_logger(__name__)


class APIClient:
    """HTTP API客户端"""
    
    def __init__(
        self,
        base_url: Optional[str] = None,
        timeout: int = 30,
        max_retries: int = 3,
    ):
        """
        初始化API客户端
        
        Args:
            base_url: API基础URL
            timeout: 请求超时时间(秒)
            max_retries: 最大重试次数
        """
        self.base_url = base_url or str(config.API_BASE_URL)
        self.timeout = timeout
        self.session = requests.Session()
        
        # 配置重试策略
        retry_strategy = UrllibRetry(
            total=max_retries,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS", "POST", "PUT", "DELETE"],
            backoff_factor=1,
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
    
    def _build_url(self, endpoint: str) -> str:
        """构建完整URL"""
        if endpoint.startswith("http"):
            return endpoint
        return f"{self.base_url.rstrip('/')}/{endpoint.lstrip('/')}"
    
    async def get(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        **kwargs,
    ) -> requests.Response:
        """GET请求"""
        url = self._build_url(endpoint)
        logger.info(f"GET {url}")
        
        response = self.session.get(
            url,
            params=params,
            headers=headers,
            timeout=self.timeout,
            **kwargs,
        )
        
        logger.info(f"响应状态码: {response.status_code}")
        return response
    
    async def post(
        self,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        json: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        **kwargs,
    ) -> requests.Response:
        """POST请求"""
        url = self._build_url(endpoint)
        logger.info(f"POST {url}")
        
        response = self.session.post(
            url,
            data=data,
            json=json,
            headers=headers,
            timeout=self.timeout,
            **kwargs,
        )
        
        logger.info(f"响应状态码: {response.status_code}")
        return response
    
    async def put(
        self,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        json: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        **kwargs,
    ) -> requests.Response:
        """PUT请求"""
        url = self._build_url(endpoint)
        logger.info(f"PUT {url}")
        
        response = self.session.put(
            url,
            data=data,
            json=json,
            headers=headers,
            timeout=self.timeout,
            **kwargs,
        )
        
        logger.info(f"响应状态码: {response.status_code}")
        return response
    
    async def delete(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        **kwargs,
    ) -> requests.Response:
        """DELETE请求"""
        url = self._build_url(endpoint)
        logger.info(f"DELETE {url}")
        
        response = self.session.delete(
            url,
            params=params,
            headers=headers,
            timeout=self.timeout,
            **kwargs,
        )
        
        logger.info(f"响应状态码: {response.status_code}")
        return response
    
    async def patch(
        self,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        json: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        **kwargs,
    ) -> requests.Response:
        """PATCH请求"""
        url = self._build_url(endpoint)
        logger.info(f"PATCH {url}")
        
        response = self.session.patch(
            url,
            data=data,
            json=json,
            headers=headers,
            timeout=self.timeout,
            **kwargs,
        )
        
        logger.info(f"响应状态码: {response.status_code}")
        return response
    
    def close(self) -> None:
        """关闭session"""
        self.session.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
