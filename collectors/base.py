"""
基础采集器抽象类
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class BaseCollector(ABC):
    """基础采集器抽象类"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化采集器
        
        Args:
            config: 采集器配置
        """
        self.config = config
        self.session_id = self._generate_session_id()
        self.start_time = datetime.now()
        self.stats = {
            'total': 0,
            'success': 0,
            'failed': 0,
            'skipped': 0
        }
        
    def _generate_session_id(self) -> str:
        """生成会话ID"""
        return f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    @abstractmethod
    def collect(self, *args, **kwargs) -> Dict[str, Any]:
        """
        执行采集任务
        
        Returns:
            采集结果统计
        """
        pass
    
    def _update_stats(self, status: str, count: int = 1):
        """更新统计信息"""
        if status in self.stats:
            self.stats[status] += count
        self.stats['total'] += count
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        end_time = datetime.now()
        duration = (end_time - self.start_time).total_seconds()
        
        return {
            **self.stats,
            'session_id': self.session_id,
            'start_time': self.start_time,
            'end_time': end_time,
            'duration_seconds': duration,
            'success_rate': self.stats['success'] / max(self.stats['total'], 1)
        }
    
    def log_progress(self, current: int, total: int, message: str = ""):
        """记录进度"""
        progress = (current / max(total, 1)) * 100
        logger.info(f"[{self.session_id}] 进度: {current}/{total} ({progress:.1f}%) {message}")
    
    def validate_config(self) -> bool:
        """验证配置"""
        required_fields = ['etf_list_path']
        for field in required_fields:
            if field not in self.config:
                logger.error(f"缺少必需配置: {field}")
                return False
        return True


class ETFCollectorMixin:
    """ETF采集器混入类"""
    
    def load_etf_list(self, file_path: str) -> List[Dict[str, Any]]:
        """
        加载ETF列表
        
        Args:
            file_path: ETF列表文件路径
            
        Returns:
            ETF列表
        """
        import pandas as pd
        
        try:
            df = pd.read_csv(file_path)
            etf_list = []
            
            for _, row in df.iterrows():
                code = str(row.get('code', '')).strip()
                name = str(row.get('name', '')).strip()
                
                # 自动判断市场
                if code.startswith('51'):
                    market = '上海'
                elif code.startswith('15') or code.startswith('16'):
                    market = '深圳'
                else:
                    market = '未知市场'
                
                etf_info = {
                    'code': code,
                    'name': name,
                    'market': market,
                }
                
                if etf_info['code']:
                    etf_list.append(etf_info)
            
            logger.info(f"加载ETF列表成功: {len(etf_list)}个ETF")
            return etf_list
            
        except Exception as e:
            logger.error(f"加载ETF列表失败: {e}")
            raise
    
    def validate_etf_code(self, code: str) -> bool:
        """验证ETF代码格式"""
        if not code or len(code) < 6:
            return False
        
        # 基本格式检查
        if not code.isalnum():
            return False
            
        return True
    
    def format_etf_code(self, code: str) -> str:
        """格式化ETF代码"""
        return code.upper().strip()
