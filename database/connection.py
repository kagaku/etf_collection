"""
数据库连接管理
"""

import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool
from contextlib import contextmanager
from typing import Generator, Optional
import logging

logger = logging.getLogger(__name__)


class DatabaseManager:
    """数据库连接管理器"""
    
    def __init__(self, config: dict):
        """
        初始化数据库管理器
        
        Args:
            config: 数据库配置字典
        """
        self.config = config
        self.engine = None
        self.SessionLocal = None
        self._create_engine()
    
    def _create_engine(self):
        """创建数据库引擎"""
        try:
            # 构建数据库URL
            db_url = self._build_database_url()
            
            # 创建引擎
            self.engine = create_engine(
                db_url,
                poolclass=QueuePool,
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True,
                pool_recycle=3600,
                echo=False
            )
            
            # 创建会话工厂
            self.SessionLocal = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine
            )
            
            logger.info("数据库引擎创建成功")
            
        except Exception as e:
            logger.error(f"创建数据库引擎失败: {e}")
            raise
    
    def _build_database_url(self) -> str:
        """构建数据库连接URL"""
        host = self.config.get('host', 'localhost')
        port = self.config.get('port', 5432)
        database = self.config.get('database', 'etf_db')
        username = self.config.get('username', 'postgres')
        password = self.config.get('password', '')
        
        return f"postgresql://{username}:{password}@{host}:{port}/{database}"
    
    @contextmanager
    def get_session(self) -> Generator:
        """获取数据库会话上下文管理器"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"数据库操作失败: {e}")
            raise
        finally:
            session.close()
    
    def test_connection(self) -> bool:
        """测试数据库连接"""
        try:
            with self.get_session() as session:
                session.execute(text("SELECT 1"))
                logger.info("数据库连接测试成功")
                return True
        except Exception as e:
            logger.error(f"数据库连接测试失败: {e}")
            return False
    
    def create_tables(self):
        """创建数据库表"""
        try:
            from .models import Base
            Base.metadata.create_all(bind=self.engine)
            logger.info("数据库表创建成功")
        except Exception as e:
            logger.error(f"创建数据库表失败: {e}")
            raise
    
    def drop_tables(self):
        """删除数据库表"""
        try:
            from .models import Base
            Base.metadata.drop_all(bind=self.engine)
            logger.info("数据库表删除成功")
        except Exception as e:
            logger.error(f"删除数据库表失败: {e}")
            raise
    
    def close(self):
        """关闭数据库连接"""
        if self.engine:
            self.engine.dispose()
            logger.info("数据库连接已关闭")


# 全局数据库管理器实例
_db_manager: Optional[DatabaseManager] = None


def init_database(config: dict) -> DatabaseManager:
    """初始化数据库管理器"""
    global _db_manager
    _db_manager = DatabaseManager(config)
    return _db_manager


def get_database_manager() -> DatabaseManager:
    """获取数据库管理器实例"""
    if _db_manager is None:
        raise RuntimeError("数据库管理器未初始化，请先调用 init_database()")
    return _db_manager


def get_session():
    """获取数据库会话"""
    return get_database_manager().get_session()

