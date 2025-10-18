"""
配置管理器
"""

import yaml
import os
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)


@dataclass
class DatabaseConfig:
    """数据库配置"""
    host: str = "localhost"
    port: int = 5432
    database: str = "etf_db"
    username: str = "postgres"
    password: str = ""


@dataclass
class CollectorConfig:
    """采集器配置"""
    etf_list_path: str = "input/list/fund_list_all_etf.csv"
    batch_size: int = 100
    request_delay: float = 0.5
    max_retries: int = 3
    enable_concurrent: bool = False
    max_workers: int = 3


@dataclass
class MonitoringConfig:
    """监控配置"""
    enable_alerts: bool = True
    enable_email: bool = False
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    alert_thresholds: Dict[str, float] = field(default_factory=lambda: {
        "max_failure_rate": 0.1,
        "max_duration_minutes": 30
    })


@dataclass
class AppConfig:
    """应用配置"""
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    collector: CollectorConfig = field(default_factory=CollectorConfig)
    monitoring: MonitoringConfig = field(default_factory=MonitoringConfig)
    
    @classmethod
    def from_yaml(cls, config_path: str) -> 'AppConfig':
        """
        从YAML文件加载配置
        
        Args:
            config_path: 配置文件路径
            
        Returns:
            应用配置对象
        """
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)
            
            # 处理环境变量替换
            config_data = cls._substitute_env_vars(config_data)
            
            # 创建配置对象
            app_config = cls()
            
            # 设置数据库配置
            if 'database' in config_data:
                db_config = config_data['database']
                app_config.database = DatabaseConfig(
                    host=db_config.get('host', 'localhost'),
                    port=db_config.get('port', 5432),
                    database=db_config.get('database', 'etf_db'),
                    username=db_config.get('username', 'postgres'),
                    password=db_config.get('password', '')
                )
            
            # 设置采集器配置
            if 'collector' in config_data:
                collector_config = config_data['collector']
                app_config.collector = CollectorConfig(
                    etf_list_path=collector_config.get('etf_list_path', 'input/list/fund_list_all_etf.csv'),
                    batch_size=collector_config.get('batch_size', 100),
                    request_delay=collector_config.get('request_delay', 0.5),
                    max_retries=collector_config.get('max_retries', 3),
                    enable_concurrent=collector_config.get('enable_concurrent', False),
                    max_workers=collector_config.get('max_workers', 3)
                )
            
            # 设置监控配置
            if 'monitoring' in config_data:
                monitoring_config = config_data['monitoring']
                app_config.monitoring = MonitoringConfig(
                    enable_alerts=monitoring_config.get('enable_alerts', True),
                    enable_email=monitoring_config.get('enable_email', False),
                    smtp_host=monitoring_config.get('smtp_host', 'smtp.gmail.com'),
                    smtp_port=monitoring_config.get('smtp_port', 587),
                    alert_thresholds=monitoring_config.get('alert_thresholds', {
                        "max_failure_rate": 0.1,
                        "max_duration_minutes": 30
                    })
                )
            
            logger.info(f"配置加载成功: {config_path}")
            return app_config
            
        except Exception as e:
            logger.error(f"加载配置文件失败: {config_path}, 错误: {e}")
            raise
    
    @staticmethod
    def _substitute_env_vars(data: Any) -> Any:
        """
        替换配置中的环境变量
        
        Args:
            data: 配置数据
            
        Returns:
            替换后的配置数据
        """
        if isinstance(data, dict):
            return {key: AppConfig._substitute_env_vars(value) for key, value in data.items()}
        elif isinstance(data, list):
            return [AppConfig._substitute_env_vars(item) for item in data]
        elif isinstance(data, str):
            return AppConfig._expand_env_vars(data)
        else:
            return data
    
    @staticmethod
    def _expand_env_vars(text: str) -> str:
        """
        展开环境变量
        
        Args:
            text: 包含环境变量的文本
            
        Returns:
            展开后的文本
        """
        import re
        
        def replace_env_var(match):
            var_expr = match.group(1)
            if ':' in var_expr:
                var_name, default_value = var_expr.split(':', 1)
                return os.getenv(var_name, default_value)
            else:
                return os.getenv(var_expr, '')
        
        # 匹配 ${VAR} 或 ${VAR:default} 格式
        pattern = r'\$\{([^}]+)\}'
        return re.sub(pattern, replace_env_var, text)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'database': {
                'host': self.database.host,
                'port': self.database.port,
                'database': self.database.database,
                'username': self.database.username,
                'password': self.database.password
            },
            'collector': {
                'etf_list_path': self.collector.etf_list_path,
                'batch_size': self.collector.batch_size,
                'request_delay': self.collector.request_delay,
                'max_retries': self.collector.max_retries,
                'enable_concurrent': self.collector.enable_concurrent,
                'max_workers': self.collector.max_workers
            },
            'monitoring': {
                'enable_alerts': self.monitoring.enable_alerts,
                'enable_email': self.monitoring.enable_email,
                'smtp_host': self.monitoring.smtp_host,
                'smtp_port': self.monitoring.smtp_port,
                'alert_thresholds': self.monitoring.alert_thresholds
            }
        }
    
    def validate(self) -> bool:
        """验证配置"""
        try:
            # 验证数据库配置
            if not self.database.host:
                logger.error("数据库主机地址不能为空")
                return False
            
            if not self.database.database:
                logger.error("数据库名称不能为空")
                return False
            
            # 验证采集器配置
            if not self.collector.etf_list_path:
                logger.error("ETF列表路径不能为空")
                return False
            
            if not os.path.exists(self.collector.etf_list_path):
                logger.error(f"ETF列表文件不存在: {self.collector.etf_list_path}")
                return False
            
            if self.collector.batch_size <= 0:
                logger.error("批次大小必须大于0")
                return False
            
            if self.collector.request_delay < 0:
                logger.error("请求延迟不能为负数")
                return False
            
            if self.collector.max_retries <= 0:
                logger.error("最大重试次数必须大于0")
                return False
            
            logger.info("配置验证通过")
            return True
            
        except Exception as e:
            logger.error(f"配置验证失败: {e}")
            return False

