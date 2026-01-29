"""API测试用例示例"""

try:
    import allure
except ImportError:
    # Mock allure when not installed
    class _AllureMock:
        class attachment_type:
            TEXT = "text"
        
        @staticmethod
        def epic(name):
            return lambda x: x
        
        @staticmethod
        def feature(name):
            return lambda x: x
        
        @staticmethod
        def story(name):
            return lambda x: x
        
        @staticmethod
        def title(name):
            return lambda x: x
        
        @staticmethod
        def attach(body, name, attachment_type=None):
            pass
    
    allure = _AllureMock()

import pytest
from framework.utils.api_client import APIClient
from framework.utils.logger import get_logger

logger = get_logger(__name__)


@allure.epic("API测试")
@allure.feature("用户API")
class TestUserAPI:
    """用户API测试套件"""
    
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        """初始化API客户端"""
        self.api_client = APIClient()
    
    @allure.story("获取用户")
    @allure.title("获取用户列表")
    @pytest.mark.api
    @pytest.mark.smoke
    async def test_get_users(self) -> None:
        """获取用户列表API测试"""
        logger.info("测试获取用户列表API")
        
        response = await self.api_client.get("/api/users")
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data or "users" in data
    
    @allure.story("创建用户")
    @allure.title("创建新用户")
    @pytest.mark.api
    async def test_create_user(self) -> None:
        """创建用户API测试"""
        logger.info("测试创建用户API")
        
        user_data = {
            "email": "newuser@example.com",
            "password": "Password123!",
            "username": "newuser",
            "first_name": "New",
            "last_name": "User"
        }
        
        response = await self.api_client.post("/api/users", json=user_data)
        
        assert response.status_code in [200, 201]
        data = response.json()
        assert data.get("code") in [200, 201] or "id" in data.get("data", {})
    
    @allure.story("更新用户")
    @allure.title("更新用户信息")
    @pytest.mark.api
    async def test_update_user(self) -> None:
        """更新用户API测试"""
        logger.info("测试更新用户API")
        
        user_id = "user_123"
        update_data = {
            "first_name": "Updated",
            "last_name": "Name"
        }
        
        response = await self.api_client.put(f"/api/users/{user_id}", json=update_data)
        
        assert response.status_code == 200
    
    @allure.story("删除用户")
    @allure.title("删除用户")
    @pytest.mark.api
    async def test_delete_user(self) -> None:
        """删除用户API测试"""
        logger.info("测试删除用户API")
        
        user_id = "user_123"
        
        response = await self.api_client.delete(f"/api/users/{user_id}")
        
        assert response.status_code in [200, 204]
