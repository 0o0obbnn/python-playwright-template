"""数据库助手 - 用于数据库操作"""

from __future__ import annotations

from typing import Any, Optional, List, Dict

from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import sessionmaker, Session

from framework.config.settings import config
from framework.utils.logger import get_logger

logger = get_logger(__name__)


class DBHelper:
    """数据库操作助手"""
    
    def __init__(self, db_url: Optional[str] = None):
        """
        初始化数据库助手
        
        Args:
            db_url: 数据库URL
        """
        self.db_url = db_url or config.database_url
        logger.info(f"初始化数据库: {self.db_url}")
        
        # 同步引擎
        self.engine = create_engine(self.db_url, echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
        
        # 异步引擎
        self.async_engine = create_async_engine(
            self.db_url.replace("postgresql://", "postgresql+asyncpg://"),
            echo=False,
        )
        self.async_sessionmaker = async_sessionmaker(
            self.async_engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )
    
    def get_session(self) -> Session:
        """获取同步session"""
        return self.SessionLocal()
    
    async def get_async_session(self) -> AsyncSession:
        """获取异步session"""
        return self.async_sessionmaker()
    
    def execute_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[Dict]:
        """执行查询"""
        with self.engine.connect() as conn:
            result = conn.execute(text(query), params or {})
            return [dict(row._mapping) for row in result.fetchall()]
    
    def execute_update(self, query: str, params: Optional[Dict[str, Any]] = None) -> int:
        """执行更新"""
        with self.engine.begin() as conn:
            result = conn.execute(text(query), params or {})
            logger.info(f"更新 {result.rowcount} 行")
            return result.rowcount
    
    async def async_execute_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[Dict]:
        """异步执行查询"""
        async with self.async_engine.connect() as conn:
            result = await conn.execute(text(query), params or {})
            return [dict(row._mapping) for row in result.fetchall()]
    
    async def async_execute_update(self, query: str, params: Optional[Dict[str, Any]] = None) -> int:
        """异步执行更新"""
        async with self.async_engine.begin() as conn:
            result = await conn.execute(text(query), params or {})
            logger.info(f"更新 {result.rowcount} 行")
            return result.rowcount
    
    def delete_all(self, table_name: str) -> int:
        """删除表中所有数据"""
        query = f"DELETE FROM {table_name}"
        return self.execute_update(query)
    
    async def async_delete_all(self, table_name: str) -> int:
        """异步删除表中所有数据"""
        query = f"DELETE FROM {table_name}"
        return await self.async_execute_update(query)
    
    def close(self) -> None:
        """关闭数据库连接"""
        self.engine.dispose()
    
    async def async_close(self) -> None:
        """关闭异步数据库连接"""
        await self.async_engine.dispose()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
