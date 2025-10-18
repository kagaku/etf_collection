"""
数据库ORM模型定义
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Index, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime
from typing import Optional

Base = declarative_base()


class ETFInfo(Base):
    """ETF基本信息表"""
    __tablename__ = 'etf_info'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(20), nullable=False, unique=True, comment='ETF代码')
    name = Column(String(100), nullable=False, default='未知ETF', comment='ETF名称')
    market = Column(String(20), nullable=False, default='未知市场', comment='交易市场')
    category = Column(String(50), comment='ETF分类')
    manager = Column(String(100), comment='基金管理人')
    inception_date = Column(DateTime, comment='成立日期')
    net_asset_value = Column(Float, comment='最新净值')
    total_shares = Column(Float, comment='总份额')
    management_fee = Column(Float, comment='管理费率')
    custodian_fee = Column(Float, comment='托管费率')
    tracking_index = Column(String(100), comment='跟踪指数')
    created_at = Column(DateTime, default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), comment='更新时间')
    
    __table_args__ = (
        Index('idx_etf_code', 'code'),
        Index('idx_etf_market', 'market'),
        Index('idx_etf_category', 'category'),
    )


class ETFPrice(Base):
    """ETF价格数据表"""
    __tablename__ = 'etf_price'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    etf_code = Column(String(20), nullable=False, comment='ETF代码')
    trade_date = Column(DateTime, nullable=False, comment='交易日期')
    open_price = Column(Float, comment='开盘价')
    high_price = Column(Float, comment='最高价')
    low_price = Column(Float, comment='最低价')
    close_price = Column(Float, comment='收盘价')
    volume = Column(Float, comment='成交量')
    turnover = Column(Float, comment='成交额')
    net_value = Column(Float, comment='净值')
    premium_rate = Column(Float, comment='溢价率')
    created_at = Column(DateTime, default=func.now(), comment='创建时间')
    
    __table_args__ = (
        UniqueConstraint('etf_code', 'trade_date', name='uq_etf_price_code_date'),
        Index('idx_etf_price_code', 'etf_code'),
        Index('idx_etf_price_date', 'trade_date'),
        Index('idx_etf_price_code_date', 'etf_code', 'trade_date'),
    )


class ETFNetValue(Base):
    """ETF净值数据表"""
    __tablename__ = 'etf_net_value'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    etf_code = Column(String(20), nullable=False, comment='ETF代码')
    nav_date = Column(DateTime, nullable=False, comment='净值日期')
    nav_value = Column(Float, nullable=False, comment='净值')
    accumulated_nav = Column(Float, comment='累计净值')
    daily_return = Column(Float, comment='日收益率')
    created_at = Column(DateTime, default=func.now(), comment='创建时间')
    
    __table_args__ = (
        UniqueConstraint('etf_code', 'nav_date', name='uq_etf_nav_code_date'),
        Index('idx_etf_nav_code', 'etf_code'),
        Index('idx_etf_nav_date', 'nav_date'),
        Index('idx_etf_nav_code_date', 'etf_code', 'nav_date'),
    )


class CollectionLog(Base):
    """数据采集日志表"""
    __tablename__ = 'collection_log'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(50), nullable=False, comment='采集会话ID')
    etf_code = Column(String(20), nullable=False, comment='ETF代码')
    collection_type = Column(String(20), nullable=False, comment='采集类型')
    start_time = Column(DateTime, nullable=False, comment='开始时间')
    end_time = Column(DateTime, comment='结束时间')
    status = Column(String(20), nullable=False, comment='状态')
    records_count = Column(Integer, comment='记录数量')
    error_message = Column(Text, comment='错误信息')
    created_at = Column(DateTime, default=func.now(), comment='创建时间')
    
    __table_args__ = (
        Index('idx_collection_session', 'session_id'),
        Index('idx_collection_code', 'etf_code'),
        Index('idx_collection_status', 'status'),
        Index('idx_collection_time', 'start_time'),
    )


class CollectionSession(Base):
    """采集会话表"""
    __tablename__ = 'collection_session'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(50), nullable=False, unique=True, comment='会话ID')
    session_name = Column(String(100), comment='会话名称')
    collection_type = Column(String(20), nullable=False, comment='采集类型')
    start_time = Column(DateTime, nullable=False, comment='开始时间')
    end_time = Column(DateTime, comment='结束时间')
    status = Column(String(20), nullable=False, comment='状态')
    total_etfs = Column(Integer, comment='总ETF数量')
    success_count = Column(Integer, comment='成功数量')
    failed_count = Column(Integer, comment='失败数量')
    config_snapshot = Column(Text, comment='配置快照')
    created_at = Column(DateTime, default=func.now(), comment='创建时间')
    
    __table_args__ = (
        Index('idx_session_id', 'session_id'),
        Index('idx_session_status', 'status'),
        Index('idx_session_time', 'start_time'),
    )


class SystemConfig(Base):
    """系统配置表"""
    __tablename__ = 'system_config'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    config_key = Column(String(100), nullable=False, unique=True, comment='配置键')
    config_value = Column(Text, comment='配置值')
    config_type = Column(String(20), default='string', comment='配置类型')
    description = Column(String(200), comment='配置描述')
    is_active = Column(Integer, default=1, comment='是否激活')
    created_at = Column(DateTime, default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), comment='更新时间')
    
    __table_args__ = (
        Index('idx_config_key', 'config_key'),
        Index('idx_config_active', 'is_active'),
    )
