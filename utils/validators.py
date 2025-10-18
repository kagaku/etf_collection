"""
数据验证器
"""

import re
from typing import Any, Dict, List, Optional, Union
from datetime import datetime, date
import logging

logger = logging.getLogger(__name__)


class DataValidator:
    """数据验证器"""
    
    @staticmethod
    def validate_etf_code(code: str) -> bool:
        """
        验证ETF代码格式
        
        Args:
            code: ETF代码
            
        Returns:
            是否有效
        """
        if not code or not isinstance(code, str):
            return False
        
        # 去除空格并转换为大写
        code = code.strip().upper()
        
        # 基本长度检查
        if len(code) < 6 or len(code) > 10:
            return False
        
        # 格式检查：6位数字或6位数字+后缀
        pattern = r'^\d{6}([A-Z]{2})?$'
        return bool(re.match(pattern, code))
    
    @staticmethod
    def validate_price(price: Union[float, int, str]) -> bool:
        """
        验证价格数据
        
        Args:
            price: 价格
            
        Returns:
            是否有效
        """
        try:
            price_float = float(price)
            return price_float >= 0 and price_float < 10000  # 合理价格范围
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def validate_volume(volume: Union[float, int, str]) -> bool:
        """
        验证成交量数据
        
        Args:
            volume: 成交量
            
        Returns:
            是否有效
        """
        try:
            volume_float = float(volume)
            return volume_float >= 0
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def validate_date(date_value: Union[str, datetime, date]) -> bool:
        """
        验证日期数据
        
        Args:
            date_value: 日期值
            
        Returns:
            是否有效
        """
        try:
            if isinstance(date_value, str):
                # 尝试解析日期字符串
                datetime.strptime(date_value, '%Y-%m-%d')
            elif isinstance(date_value, (datetime, date)):
                # 检查日期是否合理
                if isinstance(date_value, datetime):
                    date_value = date_value.date()
                
                # 检查日期范围（1990年到未来10年）
                min_date = date(1990, 1, 1)
                max_date = date.today().replace(year=date.today().year + 10)
                
                return min_date <= date_value <= max_date
            else:
                return False
            
            return True
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def validate_percentage(percentage: Union[float, int, str]) -> bool:
        """
        验证百分比数据
        
        Args:
            percentage: 百分比值
            
        Returns:
            是否有效
        """
        try:
            pct_float = float(percentage)
            return -100 <= pct_float <= 1000  # 合理百分比范围
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def validate_etf_info(etf_info: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        验证ETF基本信息
        
        Args:
            etf_info: ETF信息字典
            
        Returns:
            验证结果字典，包含错误和警告
        """
        errors = []
        warnings = []
        
        # 必需字段检查
        required_fields = ['code', 'name']
        for field in required_fields:
            if field not in etf_info or not etf_info[field]:
                errors.append(f"缺少必需字段: {field}")
        
        # ETF代码验证
        if 'code' in etf_info:
            if not DataValidator.validate_etf_code(etf_info['code']):
                errors.append(f"无效的ETF代码格式: {etf_info['code']}")
        
        # 名称验证
        if 'name' in etf_info:
            name = etf_info['name']
            if not isinstance(name, str) or len(name.strip()) < 2:
                errors.append("ETF名称不能为空或过短")
            elif len(name) > 100:
                warnings.append("ETF名称过长")
        
        # 市场验证
        if 'market' in etf_info and etf_info['market']:
            market = etf_info['market']
            valid_markets = ['上海', '深圳', 'SH', 'SZ', '上交所', '深交所']
            if market not in valid_markets:
                warnings.append(f"未知的市场: {market}")
        
        # 费率验证
        fee_fields = ['management_fee', 'custodian_fee']
        for field in fee_fields:
            if field in etf_info and etf_info[field] is not None:
                if not DataValidator.validate_percentage(etf_info[field]):
                    warnings.append(f"无效的费率格式: {field}")
        
        return {'errors': errors, 'warnings': warnings}
    
    @staticmethod
    def validate_price_data(price_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        验证价格数据
        
        Args:
            price_data: 价格数据字典
            
        Returns:
            验证结果字典
        """
        errors = []
        warnings = []
        
        # 必需字段检查
        required_fields = ['etf_code', 'trade_date']
        for field in required_fields:
            if field not in price_data or not price_data[field]:
                errors.append(f"缺少必需字段: {field}")
        
        # ETF代码验证
        if 'etf_code' in price_data:
            if not DataValidator.validate_etf_code(price_data['etf_code']):
                errors.append(f"无效的ETF代码格式: {price_data['etf_code']}")
        
        # 日期验证
        if 'trade_date' in price_data:
            if not DataValidator.validate_date(price_data['trade_date']):
                errors.append(f"无效的交易日期: {price_data['trade_date']}")
        
        # 价格字段验证
        price_fields = ['open_price', 'high_price', 'low_price', 'close_price']
        for field in price_fields:
            if field in price_data and price_data[field] is not None:
                if not DataValidator.validate_price(price_data[field]):
                    errors.append(f"无效的价格数据: {field}")
        
        # 成交量验证
        if 'volume' in price_data and price_data['volume'] is not None:
            if not DataValidator.validate_volume(price_data['volume']):
                warnings.append(f"异常的成交量数据: {price_data['volume']}")
        
        # 价格逻辑验证
        if all(field in price_data and price_data[field] is not None 
               for field in ['open_price', 'high_price', 'low_price', 'close_price']):
            
            open_price = float(price_data['open_price'])
            high_price = float(price_data['high_price'])
            low_price = float(price_data['low_price'])
            close_price = float(price_data['close_price'])
            
            if high_price < low_price:
                errors.append("最高价不能低于最低价")
            
            if high_price < max(open_price, close_price):
                errors.append("最高价应该大于等于开盘价和收盘价")
            
            if low_price > min(open_price, close_price):
                errors.append("最低价应该小于等于开盘价和收盘价")
        
        return {'errors': errors, 'warnings': warnings}
    
    @staticmethod
    def validate_net_value_data(nav_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        验证净值数据
        
        Args:
            nav_data: 净值数据字典
            
        Returns:
            验证结果字典
        """
        errors = []
        warnings = []
        
        # 必需字段检查
        required_fields = ['etf_code', 'nav_date', 'nav_value']
        for field in required_fields:
            if field not in nav_data or nav_data[field] is None:
                errors.append(f"缺少必需字段: {field}")
        
        # ETF代码验证
        if 'etf_code' in nav_data:
            if not DataValidator.validate_etf_code(nav_data['etf_code']):
                errors.append(f"无效的ETF代码格式: {nav_data['etf_code']}")
        
        # 日期验证
        if 'nav_date' in nav_data:
            if not DataValidator.validate_date(nav_data['nav_date']):
                errors.append(f"无效的净值日期: {nav_data['nav_date']}")
        
        # 净值验证
        if 'nav_value' in nav_data and nav_data['nav_value'] is not None:
            if not DataValidator.validate_price(nav_data['nav_value']):
                errors.append(f"无效的净值数据: {nav_data['nav_value']}")
        
        # 日收益率验证
        if 'daily_return' in nav_data and nav_data['daily_return'] is not None:
            if not DataValidator.validate_percentage(nav_data['daily_return']):
                warnings.append(f"异常的日收益率: {nav_data['daily_return']}")
        
        return {'errors': errors, 'warnings': warnings}
    
    @staticmethod
    def clean_etf_code(code: str) -> str:
        """
        清理ETF代码
        
        Args:
            code: 原始ETF代码
            
        Returns:
            清理后的ETF代码
        """
        if not code:
            return ""
        
        # 去除空格并转换为大写
        cleaned = code.strip().upper()
        
        # 移除非字母数字字符
        cleaned = re.sub(r'[^A-Z0-9]', '', cleaned)
        
        return cleaned
    
    @staticmethod
    def clean_price_data(price_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        清理价格数据
        
        Args:
            price_data: 原始价格数据
            
        Returns:
            清理后的价格数据
        """
        cleaned = price_data.copy()
        
        # 清理ETF代码
        if 'etf_code' in cleaned:
            cleaned['etf_code'] = DataValidator.clean_etf_code(cleaned['etf_code'])
        
        # 清理数值字段
        numeric_fields = ['open_price', 'high_price', 'low_price', 'close_price', 
                         'volume', 'turnover', 'net_value', 'premium_rate']
        
        for field in numeric_fields:
            if field in cleaned and cleaned[field] is not None:
                try:
                    cleaned[field] = float(cleaned[field])
                except (ValueError, TypeError):
                    cleaned[field] = None
        
        return cleaned

