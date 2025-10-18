"""
数据获取器
"""

import akshare as ak
import pandas as pd
import time
import requests
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import logging
import random
import ssl
import urllib3

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 导入akshare补丁
from akshare_patch import apply_akshare_patch, remove_akshare_patch

logger = logging.getLogger(__name__)


class DataFetcher:
    """数据获取器"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化数据获取器
        
        Args:
            config: 配置信息
        """
        self.config = config
        self.request_delay = config.get('request_delay', 0.5)
        self.max_retries = config.get('max_retries', 3)
        
        # 配置请求会话
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # 禁用代理（避免代理问题）
        self.session.proxies = {'http': None, 'https': None}
        
        # 设置超时和重试
        self.timeout = 30
        self.backoff_factor = 2
        
        # 应用网络修复
        self._apply_network_fixes()
        
        # 应用akshare补丁
        apply_akshare_patch()
    
    def _apply_network_fixes(self):
        """应用网络修复措施"""
        try:
            # 设置SSL上下文
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
            
            # 设置默认socket超时
            import socket
            socket.setdefaulttimeout(30)
            
            # 设置akshare的cookie和headers
            self._setup_akshare_config()
            
            logger.info("已应用网络修复措施")
            
        except Exception as e:
            logger.warning(f"应用网络修复措施失败: {e}")
    
    def _setup_akshare_config(self):
        """设置akshare配置"""
        try:
            # 设置akshare的cookie
            ak.set_config(
                cookie="em_hq_fls=js; qgqp_b_id=4c4b4c4b4c4b4c4b4c4b4c4b4c4b4c4b; st_si=12345678901234567890123456789012; st_asi=delete; st_pvi=12345678901234567890123456789012; st_sp=2023-01-01%2012%3A00%3A00; st_inirUrl=https%3A%2F%2Fwww.eastmoney.com%2F; st_sn=1; st_psi=12345678901234567890123456789012",
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            
            # 设置akshare的请求配置
            ak.set_config(
                timeout=30,
                retry=3,
                retry_wait=2
            )
            
            logger.info("已设置akshare配置")
            
        except Exception as e:
            logger.warning(f"设置akshare配置失败: {e}")
        
    def fetch_etf_price_data(self, etf_code: str, days_back: int = 30) -> Optional[pd.DataFrame]:
        """
        获取ETF价格数据（多接口备用）
        
        Args:
            etf_code: ETF代码
            days_back: 获取最近N天的数据
            
        Returns:
            ETF价格数据DataFrame
        """
        # 首先检查ETF代码是否有效
        if not self._is_valid_etf_code(etf_code):
            logger.warning(f"ETF代码可能无效，跳过价格数据获取: {etf_code}")
            return None
        
        # 只使用稳定的新浪接口
        methods = [
            ('fund_etf_hist_sina', self._fetch_etf_price_method4) # fund_etf_hist_sina - 唯一稳定接口
        ]
        
        # 直接使用新浪接口
        method_name, method = methods[0]
        try:
            logger.info(f"使用{method_name}获取ETF价格数据: {etf_code}")
            df = method(etf_code, days_back)
            
            if df is not None and not df.empty:
                logger.info(f"{method_name}成功获取ETF价格数据: {etf_code}, 记录数: {len(df)}")
                return df
            else:
                logger.warning(f"{method_name}返回空数据: {etf_code}")
                return None
                
        except Exception as e:
            logger.error(f"{method_name}获取ETF价格数据失败: {etf_code}, 错误: {e}")
            return None
    
    def _is_valid_etf_code(self, etf_code: str) -> bool:
        """
        检查ETF代码是否有效
        
        Args:
            etf_code: ETF代码
            
        Returns:
            是否有效
        """
        # 基本格式检查
        if not etf_code or len(etf_code) != 6:
            return False
        
        # 检查是否为数字
        if not etf_code.isdigit():
            return False
        
        # 检查ETF代码前缀（常见的ETF代码前缀）
        valid_prefixes = ['51', '52', '15', '16', '50', '58', '59']
        if not any(etf_code.startswith(prefix) for prefix in valid_prefixes):
            logger.warning(f"ETF代码前缀可能无效: {etf_code}")
            return False
        
        return True
    
    
    def _fetch_etf_price_method4(self, etf_code: str, days_back: int) -> Optional[pd.DataFrame]:
        """方法4: 使用fund_etf_hist_sina接口"""
        for attempt in range(self.max_retries):
            try:
                # 计算日期范围
                end_date = datetime.now()
                start_date = end_date - timedelta(days=days_back)
                
                # 添加随机延迟
                time.sleep(random.uniform(2.0, 3.0))
                
                # fund_etf_hist_sina只接受symbol参数，需要转换ETF代码格式
                # 将ETF代码转换为新浪格式（如159919 -> sz159919）
                if etf_code.startswith(('51', '52')):
                    sina_symbol = f"sh{etf_code}"  # 上海ETF
                else:
                    sina_symbol = f"sz{etf_code}"  # 深圳ETF
                
                logger.debug(f"调用fund_etf_hist_sina: {sina_symbol}")
                
                df = ak.fund_etf_hist_sina(symbol=sina_symbol)
                
                logger.debug(f"fund_etf_hist_sina返回结果: {type(df)}, 长度: {len(df) if df is not None else 'None'}")
                
                if df is not None and not df.empty:
                    logger.debug(f"成功获取数据，列名: {list(df.columns)}")
                    # 过滤日期范围
                    df['date'] = pd.to_datetime(df['date'])
                    df = df[(df['date'] >= start_date) & (df['date'] <= end_date)]
                    
                    if not df.empty:
                        return self._standardize_price_columns_sina(df)
                    else:
                        logger.warning(f"fund_etf_hist_sina返回空数据（日期过滤后）: {etf_code}")
                        return None
                else:
                    logger.warning(f"fund_etf_hist_sina返回空数据: {etf_code}")
                    return None
                    
            except Exception as e:
                logger.warning(f"fund_etf_hist_sina尝试{attempt + 1}失败: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.request_delay * (attempt + 1) * self.backoff_factor)
                else:
                    raise e
        
        return None
    
    
    def fetch_etf_info(self, etf_code: str) -> Optional[Dict[str, Any]]:
        """
        获取ETF基本信息（多接口备用）
        
        Args:
            etf_code: ETF代码
            
        Returns:
            ETF基本信息字典
        """
        # 首先检查ETF代码是否有效
        if not self._is_valid_etf_code(etf_code):
            logger.warning(f"ETF代码可能无效，跳过基本信息获取: {etf_code}")
            # 返回默认信息而不是None
            return {
                'code': etf_code,
                'name': f'未知ETF_{etf_code}',
                'market': '未知市场',
                'category': None,
                'manager': None,
                'inception_date': None,
                'net_asset_value': None,
                'total_shares': None,
                'management_fee': None,
                'custodian_fee': None,
                'tracking_index': None
            }
        
        # 尝试多个接口
        methods = [
            self._fetch_etf_info_method1,
            self._fetch_etf_info_method2,
            self._fetch_etf_info_method3
        ]
        
        for method_idx, method in enumerate(methods, 1):
            try:
                logger.info(f"尝试方法{method_idx}获取ETF基本信息: {etf_code}")
                info = method(etf_code)
                
                if info is not None:
                    logger.info(f"方法{method_idx}成功获取ETF基本信息: {etf_code}")
                    return info
                    
            except Exception as e:
                logger.warning(f"方法{method_idx}获取ETF基本信息失败: {etf_code}, 错误: {e}")
                continue
        
        logger.error(f"所有方法都失败，无法获取ETF基本信息: {etf_code}")
        
        # 返回基本的ETF信息，避免数据库约束错误
        return {
            'code': etf_code,
            'name': f'ETF-{etf_code}',
            'market': '上海' if etf_code.startswith('51') else '深圳',
            'category': 'ETF',
            'manager': '',
            'inception_date': None,
            'net_asset_value': None,
            'total_shares': None,
            'management_fee': None,
            'custodian_fee': None,
            'tracking_index': ''
        }
    
    def _fetch_etf_info_method1(self, etf_code: str) -> Optional[Dict[str, Any]]:
        """方法1: 使用fund_name_em接口"""
        for attempt in range(self.max_retries):
            try:
                time.sleep(random.uniform(0.5, 1.0))
                
                info_df = ak.fund_name_em()
                
                if info_df is not None and not info_df.empty:
                    etf_info = info_df[info_df['基金代码'] == etf_code]
                    
                    if not etf_info.empty:
                        info = etf_info.iloc[0].to_dict()
                        return self._standardize_info_dict(info)
                        
            except Exception as e:
                logger.warning(f"fund_etf_hist_em尝试{attempt + 1}失败: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.request_delay * (attempt + 1) * self.backoff_factor)
                else:
                    raise e
        
        return None
    
    def _fetch_etf_info_method2(self, etf_code: str) -> Optional[Dict[str, Any]]:
        """方法2: 使用fund_etf_basic_info_em接口"""
        for attempt in range(self.max_retries):
            try:
                time.sleep(random.uniform(1.0, 1.5))
                
                info_df = ak.fund_etf_basic_info_em()
                
                if info_df is not None and not info_df.empty:
                    etf_info = info_df[info_df['代码'] == etf_code]
                    
                    if not etf_info.empty:
                        info = etf_info.iloc[0].to_dict()
                        return self._standardize_info_dict(info)
                        
            except Exception as e:
                logger.warning(f"方法2尝试{attempt + 1}失败: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.request_delay * (attempt + 1) * self.backoff_factor)
                else:
                    raise e
        
        return None
    
    def _fetch_etf_info_method3(self, etf_code: str) -> Optional[Dict[str, Any]]:
        """方法3: 使用stock_individual_info_em接口"""
        for attempt in range(self.max_retries):
            try:
                time.sleep(random.uniform(1.5, 2.0))
                
                info_df = ak.stock_individual_info_em(symbol=etf_code)
                
                if info_df is not None and not info_df.empty:
                    # 转换为字典格式
                    info = {
                        'code': etf_code,
                        'name': info_df.get('股票简称', ''),
                        'market': '上海' if etf_code.startswith('51') else '深圳',
                        'category': 'ETF',
                        'manager': '',
                        'inception_date': None,
                        'net_asset_value': None,
                        'total_shares': None,
                        'management_fee': None,
                        'custodian_fee': None,
                        'tracking_index': ''
                    }
                    return info
                        
            except Exception as e:
                logger.warning(f"方法3尝试{attempt + 1}失败: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.request_delay * (attempt + 1) * self.backoff_factor)
                else:
                    raise e
        
        return None
    
    
    
    def _standardize_price_columns_sina(self, df: pd.DataFrame) -> pd.DataFrame:
        """标准化新浪接口返回的价格数据列名"""
        column_mapping = {
            'date': 'trade_date',
            'open': 'open_price',
            'close': 'close_price',
            'high': 'high_price',
            'low': 'low_price',
            'volume': 'volume',
        }
        
        df = df.rename(columns=column_mapping)
        
        # 转换日期格式
        if 'trade_date' in df.columns:
            df['trade_date'] = pd.to_datetime(df['trade_date'])
        
        # 添加成交额字段（设为None，因为新浪接口没有这个字段）
        if 'turnover' not in df.columns:
            df['turnover'] = None
        
        # 只保留数据库模型中存在的字段
        valid_columns = ['trade_date', 'open_price', 'high_price', 'low_price', 
                        'close_price', 'volume', 'turnover']
        
        # 过滤掉不存在的列
        existing_columns = [col for col in valid_columns if col in df.columns]
        df = df[existing_columns]
        
        return df
    
    
    def _standardize_info_dict(self, info: Dict[str, Any]) -> Dict[str, Any]:
        """标准化ETF信息字典"""
        mapping = {
            '基金代码': 'code',
            '基金简称': 'name',  # 添加基金简称映射
            '名称': 'name',
            '市场': 'market',
            '分类': 'category',
            '管理人': 'manager',
            '成立日期': 'inception_date',
            '最新净值': 'net_asset_value',
            '总份额': 'total_shares',
            '管理费率': 'management_fee',
            '托管费率': 'custodian_fee',
            '跟踪指数': 'tracking_index'
        }
        
        standardized = {}
        for old_key, new_key in mapping.items():
            if old_key in info and info[old_key] is not None:
                standardized[new_key] = info[old_key]
        
        # 确保必需字段有默认值
        if 'code' not in standardized:
            standardized['code'] = ''
        if 'name' not in standardized or standardized['name'] is None:
            standardized['name'] = '未知ETF'
        if 'market' not in standardized or standardized['market'] is None:
            standardized['market'] = '未知市场'
        
        return standardized
    
    def test_connection(self) -> bool:
        """测试数据源连接"""
        try:
            # 尝试获取一个简单的数据来测试连接
            test_df = ak.fund_etf_basic_info_em()
            return test_df is not None and not test_df.empty
        except Exception as e:
            logger.error(f"测试数据源连接失败: {e}")
            return False
