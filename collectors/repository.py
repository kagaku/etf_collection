"""
数据访问层
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
import logging

from database.models import ETFInfo, ETFPrice, ETFNetValue, CollectionLog, CollectionSession
from database.connection import get_session

logger = logging.getLogger(__name__)


class ETFRepository:
    """ETF数据访问层"""
    
    def __init__(self):
        self.session_manager = get_session
    
    def save_etf_info(self, etf_info: Dict[str, Any]) -> bool:
        """
        保存ETF基本信息
        
        Args:
            etf_info: ETF信息字典
            
        Returns:
            是否保存成功
        """
        try:
            with self.session_manager() as session:
                # 检查是否已存在
                existing = session.query(ETFInfo).filter(
                    ETFInfo.code == etf_info['code']
                ).first()
                
                if existing:
                    # 更新现有记录
                    for key, value in etf_info.items():
                        if hasattr(existing, key):
                            setattr(existing, key, value)
                    existing.updated_at = datetime.now()
                else:
                    # 创建新记录
                    new_etf = ETFInfo(**etf_info)
                    session.add(new_etf)
                
                logger.info(f"保存ETF基本信息成功: {etf_info['code']}")
                return True
                
        except Exception as e:
            logger.error(f"保存ETF基本信息失败: {e}")
            return False
    
    def save_etf_prices(self, etf_code: str, price_data: List[Dict[str, Any]]) -> int:
        """
        保存ETF价格数据
        
        Args:
            etf_code: ETF代码
            price_data: 价格数据列表
            
        Returns:
            保存的记录数
        """
        saved_count = 0
        
        try:
            with self.session_manager() as session:
                for price_record in price_data:
                    # 检查是否已存在
                    existing = session.query(ETFPrice).filter(
                        and_(
                            ETFPrice.etf_code == etf_code,
                            ETFPrice.trade_date == price_record['trade_date']
                        )
                    ).first()
                    
                    if existing:
                        # 更新现有记录
                        for key, value in price_record.items():
                            if hasattr(existing, key):
                                setattr(existing, key, value)
                    else:
                        # 创建新记录
                        price_record['etf_code'] = etf_code
                        new_price = ETFPrice(**price_record)
                        session.add(new_price)
                    
                    saved_count += 1
                
                logger.info(f"保存ETF价格数据成功: {etf_code}, 记录数: {saved_count}")
                
        except Exception as e:
            logger.error(f"保存ETF价格数据失败: {etf_code}, 错误: {e}")
            return 0
        
        return saved_count
    
    def save_etf_net_values(self, etf_code: str, net_value_data: List[Dict[str, Any]]) -> int:
        """
        保存ETF净值数据
        
        Args:
            etf_code: ETF代码
            net_value_data: 净值数据列表
            
        Returns:
            保存的记录数
        """
        saved_count = 0
        
        try:
            with self.session_manager() as session:
                for nav_record in net_value_data:
                    # 检查是否已存在
                    existing = session.query(ETFNetValue).filter(
                        and_(
                            ETFNetValue.etf_code == etf_code,
                            ETFNetValue.nav_date == nav_record['nav_date']
                        )
                    ).first()
                    
                    if existing:
                        # 更新现有记录
                        for key, value in nav_record.items():
                            if hasattr(existing, key):
                                setattr(existing, key, value)
                    else:
                        # 创建新记录
                        nav_record['etf_code'] = etf_code
                        new_nav = ETFNetValue(**nav_record)
                        session.add(new_nav)
                    
                    saved_count += 1
                
                logger.info(f"保存ETF净值数据成功: {etf_code}, 记录数: {saved_count}")
                
        except Exception as e:
            logger.error(f"保存ETF净值数据失败: {etf_code}, 错误: {e}")
            return 0
        
        return saved_count
    
    def get_etf_info(self, etf_code: str) -> Optional[Dict[str, Any]]:
        """
        获取ETF基本信息
        
        Args:
            etf_code: ETF代码
            
        Returns:
            ETF信息字典
        """
        try:
            with self.session_manager() as session:
                etf = session.query(ETFInfo).filter(ETFInfo.code == etf_code).first()
                
                if etf:
                    return {
                        'id': etf.id,
                        'code': etf.code,
                        'name': etf.name,
                        'market': etf.market,
                        'category': etf.category,
                        'manager': etf.manager,
                        'inception_date': etf.inception_date,
                        'net_asset_value': etf.net_asset_value,
                        'total_shares': etf.total_shares,
                        'management_fee': etf.management_fee,
                        'custodian_fee': etf.custodian_fee,
                        'tracking_index': etf.tracking_index,
                        'created_at': etf.created_at,
                        'updated_at': etf.updated_at
                    }
                return None
                
        except Exception as e:
            logger.error(f"获取ETF基本信息失败: {etf_code}, 错误: {e}")
            return None
    
    def get_etf_latest_price(self, etf_code: str) -> Optional[Dict[str, Any]]:
        """
        获取ETF最新价格
        
        Args:
            etf_code: ETF代码
            
        Returns:
            最新价格信息
        """
        try:
            with self.session_manager() as session:
                latest_price = session.query(ETFPrice).filter(
                    ETFPrice.etf_code == etf_code
                ).order_by(desc(ETFPrice.trade_date)).first()
                
                if latest_price:
                    return {
                        'etf_code': latest_price.etf_code,
                        'trade_date': latest_price.trade_date,
                        'open_price': latest_price.open_price,
                        'high_price': latest_price.high_price,
                        'low_price': latest_price.low_price,
                        'close_price': latest_price.close_price,
                        'volume': latest_price.volume,
                        'turnover': latest_price.turnover,
                        'net_value': latest_price.net_value,
                        'premium_rate': latest_price.premium_rate
                    }
                return None
                
        except Exception as e:
            logger.error(f"获取ETF最新价格失败: {etf_code}, 错误: {e}")
            return None
    
    def get_etf_price_history(self, etf_code: str, days: int = 30) -> List[Dict[str, Any]]:
        """
        获取ETF价格历史
        
        Args:
            etf_code: ETF代码
            days: 获取最近N天的数据
            
        Returns:
            价格历史列表
        """
        try:
            with self.session_manager() as session:
                cutoff_date = datetime.now() - timedelta(days=days)
                
                prices = session.query(ETFPrice).filter(
                    and_(
                        ETFPrice.etf_code == etf_code,
                        ETFPrice.trade_date >= cutoff_date
                    )
                ).order_by(ETFPrice.trade_date).all()
                
                return [
                    {
                        'etf_code': price.etf_code,
                        'trade_date': price.trade_date,
                        'open_price': price.open_price,
                        'high_price': price.high_price,
                        'low_price': price.low_price,
                        'close_price': price.close_price,
                        'volume': price.volume,
                        'turnover': price.turnover,
                        'net_value': price.net_value,
                        'premium_rate': price.premium_rate
                    }
                    for price in prices
                ]
                
        except Exception as e:
            logger.error(f"获取ETF价格历史失败: {etf_code}, 错误: {e}")
            return []
    
    def log_collection(self, log_data: Dict[str, Any]) -> bool:
        """
        记录采集日志
        
        Args:
            log_data: 日志数据
            
        Returns:
            是否记录成功
        """
        try:
            with self.session_manager() as session:
                log_entry = CollectionLog(**log_data)
                session.add(log_entry)
                logger.info(f"记录采集日志成功: {log_data.get('etf_code', 'unknown')}")
                return True
                
        except Exception as e:
            logger.error(f"记录采集日志失败: {e}")
            return False
    
    def create_collection_session(self, session_data: Dict[str, Any]) -> bool:
        """
        创建采集会话
        
        Args:
            session_data: 会话数据
            
        Returns:
            是否创建成功
        """
        try:
            with self.session_manager() as session:
                collection_session = CollectionSession(**session_data)
                session.add(collection_session)
                logger.info(f"创建采集会话成功: {session_data.get('session_id', 'unknown')}")
                return True
                
        except Exception as e:
            logger.error(f"创建采集会话失败: {e}")
            return False
    
    def update_collection_session(self, session_id: str, update_data: Dict[str, Any]) -> bool:
        """
        更新采集会话
        
        Args:
            session_id: 会话ID
            update_data: 更新数据
            
        Returns:
            是否更新成功
        """
        try:
            with self.session_manager() as session:
                collection_session = session.query(CollectionSession).filter(
                    CollectionSession.session_id == session_id
                ).first()
                
                if collection_session:
                    for key, value in update_data.items():
                        if hasattr(collection_session, key):
                            setattr(collection_session, key, value)
                    
                    logger.info(f"更新采集会话成功: {session_id}")
                    return True
                else:
                    logger.warning(f"未找到采集会话: {session_id}")
                    return False
                
        except Exception as e:
            logger.error(f"更新采集会话失败: {session_id}, 错误: {e}")
            return False

