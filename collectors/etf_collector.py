"""
ETF历史数据采集器（重构版）
"""

import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import logging
import time

from .base import BaseCollector, ETFCollectorMixin
from .data_fetcher import DataFetcher
from .repository import ETFRepository

logger = logging.getLogger(__name__)


class ETFHistoricalDataCollector(BaseCollector, ETFCollectorMixin):
    """ETF历史数据采集器"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化ETF采集器
        
        Args:
            config: 采集器配置
        """
        super().__init__(config)
        self.data_fetcher = DataFetcher(config)
        self.repository = ETFRepository()
        self.batch_size = config.get('batch_size', 100)
        self.request_delay = config.get('request_delay', 0.5)
        
    def collect(self, etf_codes: Optional[List[str]] = None, days_back: int = 30) -> Dict[str, Any]:
        """
        执行ETF数据采集
        
        Args:
            etf_codes: 指定ETF代码列表，None表示采集所有ETF
            days_back: 采集最近N天的数据
            
        Returns:
            采集结果统计
        """
        logger.info(f"开始ETF数据采集 - 会话ID: {self.session_id}")
        
        # 验证配置
        if not self.validate_config():
            raise ValueError("配置验证失败")
        
        # 获取ETF列表
        if etf_codes is None:
            etf_list = self.load_etf_list(self.config['etf_list_path'])
            etf_codes = [etf['code'] for etf in etf_list]
        
        # 创建采集会话
        self._create_collection_session(len(etf_codes))
        
        # 执行采集
        self._collect_etf_data(etf_codes, days_back)
        
        # 更新会话状态
        self._update_collection_session()
        
        # 返回统计结果
        return self.get_stats()
    
    def collect_specific(self, etf_codes: List[str], days_back: int = 30) -> Dict[str, Any]:
        """
        采集指定ETF的数据
        
        Args:
            etf_codes: ETF代码列表
            days_back: 采集最近N天的数据
            
        Returns:
            采集结果统计
        """
        logger.info(f"开始采集指定ETF数据: {etf_codes}")
        return self.collect(etf_codes, days_back)
    
    def collect_daily(self, days_back: int = 7) -> Dict[str, Any]:
        """
        日常增量采集
        
        Args:
            days_back: 采集最近N天的数据
            
        Returns:
            采集结果统计
        """
        logger.info(f"开始日常增量采集 - 最近{days_back}天")
        
        # 获取ETF列表
        etf_list = self.load_etf_list(self.config['etf_list_path'])
        etf_codes = [etf['code'] for etf in etf_list]
        
        return self.collect(etf_codes, days_back)
    
    def _collect_etf_data(self, etf_codes: List[str], days_back: int):
        """执行ETF数据采集"""
        total_count = len(etf_codes)
        
        for i, etf_code in enumerate(etf_codes):
            try:
                # 记录进度
                self.log_progress(i + 1, total_count, f"采集ETF: {etf_code}")
                
                # 验证ETF代码
                if not self.validate_etf_code(etf_code):
                    logger.warning(f"无效的ETF代码: {etf_code}")
                    self._update_stats('skipped')
                    continue
                
                # 格式化ETF代码
                formatted_code = self.format_etf_code(etf_code)
                
                # 采集ETF数据
                success = self._collect_single_etf(formatted_code, days_back)
                
                if success:
                    self._update_stats('success')
                else:
                    self._update_stats('failed')
                
                # 请求延迟
                if i < total_count - 1:  # 最后一个不需要延迟
                    time.sleep(self.request_delay)
                
            except Exception as e:
                logger.error(f"采集ETF数据异常: {etf_code}, 错误: {e}")
                self._update_stats('failed')
                self._log_collection_error(etf_code, str(e))
    
    def _collect_single_etf(self, etf_code: str, days_back: int) -> bool:
        """
        采集单个ETF的数据
        
        Args:
            etf_code: ETF代码
            days_back: 采集最近N天的数据
            
        Returns:
            是否采集成功
        """
        try:
            # 记录采集开始
            start_time = datetime.now()
            
            # 1. 获取ETF基本信息
            etf_info = self.data_fetcher.fetch_etf_info(etf_code)
            if etf_info:
                self.repository.save_etf_info(etf_info)
            
            # 2. 获取ETF价格数据
            price_data = self.data_fetcher.fetch_etf_price_data(etf_code, days_back)
            if price_data is not None and not price_data.empty:
                price_records = price_data.to_dict('records')
                saved_count = self.repository.save_etf_prices(etf_code, price_records)
                logger.info(f"ETF价格数据采集成功: {etf_code}, 保存记录: {saved_count}")
            else:
                logger.warning(f"ETF价格数据为空: {etf_code}")
            
            
            # 记录采集日志
            end_time = datetime.now()
            self._log_collection_success(etf_code, start_time, end_time)
            
            return True
            
        except Exception as e:
            logger.error(f"采集单个ETF数据失败: {etf_code}, 错误: {e}")
            return False
    
    def _create_collection_session(self, total_etfs: int):
        """创建采集会话"""
        session_data = {
            'session_id': self.session_id,
            'session_name': f"ETF数据采集_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'collection_type': 'historical',
            'start_time': self.start_time,
            'status': 'running',
            'total_etfs': total_etfs,
            'success_count': 0,
            'failed_count': 0,
            'config_snapshot': str(self.config)
        }
        
        self.repository.create_collection_session(session_data)
    
    def _update_collection_session(self):
        """更新采集会话"""
        stats = self.get_stats()
        update_data = {
            'end_time': stats['end_time'],
            'status': 'completed' if stats['failed'] == 0 else 'completed_with_errors',
            'success_count': stats['success'],
            'failed_count': stats['failed']
        }
        
        self.repository.update_collection_session(self.session_id, update_data)
    
    def _log_collection_success(self, etf_code: str, start_time: datetime, end_time: datetime):
        """记录采集成功日志"""
        log_data = {
            'session_id': self.session_id,
            'etf_code': etf_code,
            'collection_type': 'historical',
            'start_time': start_time,
            'end_time': end_time,
            'status': 'success',
            'records_count': 0,  # 这里可以统计实际记录数
            'error_message': None
        }
        
        self.repository.log_collection(log_data)
    
    def _log_collection_error(self, etf_code: str, error_message: str):
        """记录采集错误日志"""
        log_data = {
            'session_id': self.session_id,
            'etf_code': etf_code,
            'collection_type': 'historical',
            'start_time': datetime.now(),
            'end_time': datetime.now(),
            'status': 'failed',
            'records_count': 0,
            'error_message': error_message
        }
        
        self.repository.log_collection(log_data)
    
    def test_data_source(self) -> bool:
        """测试数据源连接"""
        return self.data_fetcher.test_connection()
    
    def get_collection_summary(self) -> Dict[str, Any]:
        """获取采集摘要"""
        stats = self.get_stats()
        
        return {
            'session_id': self.session_id,
            'collection_time': stats['duration_seconds'],
            'total_etfs': stats['total'],
            'successful_etfs': stats['success'],
            'failed_etfs': stats['failed'],
            'skipped_etfs': stats['skipped'],
            'success_rate': f"{stats['success_rate']:.2%}",
            'start_time': stats['start_time'].strftime('%Y-%m-%d %H:%M:%S'),
            'end_time': stats['end_time'].strftime('%Y-%m-%d %H:%M:%S')
        }

