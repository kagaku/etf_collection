"""
日志配置
"""

import logging
import logging.handlers
import os
from datetime import datetime
from typing import Optional
import colorlog


class LoggerConfig:
    """日志配置管理器"""
    
    def __init__(self, log_dir: str = "logs", log_level: str = "INFO"):
        """
        初始化日志配置
        
        Args:
            log_dir: 日志目录
            log_level: 日志级别
        """
        self.log_dir = log_dir
        self.log_level = getattr(logging, log_level.upper(), logging.INFO)
        
        # 确保日志目录存在
        os.makedirs(log_dir, exist_ok=True)
        
        # 配置日志
        self._setup_logging()
    
    def _setup_logging(self):
        """设置日志配置"""
        # 创建根日志器
        root_logger = logging.getLogger()
        root_logger.setLevel(self.log_level)
        
        # 清除现有处理器
        root_logger.handlers.clear()
        
        # 控制台处理器（带颜色）
        console_handler = colorlog.StreamHandler()
        console_handler.setLevel(self.log_level)
        
        console_formatter = colorlog.ColoredFormatter(
            '%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S',
            log_colors={
                'DEBUG': 'cyan',
                'INFO': 'green',
                'WARNING': 'yellow',
                'ERROR': 'red',
                'CRITICAL': 'red,bg_white',
            }
        )
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
        
        # 主日志文件处理器
        main_log_file = os.path.join(self.log_dir, 'etf_collector.log')
        main_handler = logging.handlers.RotatingFileHandler(
            main_log_file,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        main_handler.setLevel(self.log_level)
        
        main_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        main_handler.setFormatter(main_formatter)
        root_logger.addHandler(main_handler)
        
        # 错误日志文件处理器
        error_log_file = os.path.join(self.log_dir, 'error.log')
        error_handler = logging.handlers.RotatingFileHandler(
            error_log_file,
            maxBytes=5*1024*1024,  # 5MB
            backupCount=3,
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(main_formatter)
        root_logger.addHandler(error_handler)
        
        # 设置第三方库日志级别
        logging.getLogger('urllib3').setLevel(logging.WARNING)
        logging.getLogger('requests').setLevel(logging.WARNING)
        logging.getLogger('akshare').setLevel(logging.WARNING)
        logging.getLogger('sqlalchemy').setLevel(logging.WARNING)
    
    def get_logger(self, name: str) -> logging.Logger:
        """
        获取指定名称的日志器
        
        Args:
            name: 日志器名称
            
        Returns:
            日志器实例
        """
        return logging.getLogger(name)
    
    def add_file_handler(self, logger_name: str, filename: str, level: int = logging.INFO):
        """
        为指定日志器添加文件处理器
        
        Args:
            logger_name: 日志器名称
            filename: 文件名
            level: 日志级别
        """
        logger = logging.getLogger(logger_name)
        
        log_file = os.path.join(self.log_dir, filename)
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=5*1024*1024,  # 5MB
            backupCount=3,
            encoding='utf-8'
        )
        file_handler.setLevel(level)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
    
    def archive_old_logs(self, days_to_keep: int = 30):
        """
        归档旧日志文件
        
        Args:
            days_to_keep: 保留天数
        """
        try:
            import time
            import shutil
            
            archive_dir = os.path.join(self.log_dir, 'archive')
            os.makedirs(archive_dir, exist_ok=True)
            
            cutoff_time = time.time() - (days_to_keep * 24 * 60 * 60)
            
            for filename in os.listdir(self.log_dir):
                if filename.endswith('.log'):
                    file_path = os.path.join(self.log_dir, filename)
                    file_time = os.path.getmtime(file_path)
                    
                    if file_time < cutoff_time:
                        archive_path = os.path.join(archive_dir, filename)
                        shutil.move(file_path, archive_path)
                        logging.info(f"归档日志文件: {filename}")
            
        except Exception as e:
            logging.error(f"归档旧日志失败: {e}")


def setup_logging(log_dir: str = "logs", log_level: str = "INFO") -> LoggerConfig:
    """
    设置日志配置
    
    Args:
        log_dir: 日志目录
        log_level: 日志级别
        
    Returns:
        日志配置管理器
    """
    return LoggerConfig(log_dir, log_level)


def get_logger(name: str) -> logging.Logger:
    """
    获取日志器
    
    Args:
        name: 日志器名称
        
    Returns:
        日志器实例
    """
    return logging.getLogger(name)

