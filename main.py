#!/usr/bin/env python3
"""
ETF数据采集系统 - 主程序入口
"""

import argparse
import sys
import os
from typing import Dict, Any

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from collectors.etf_collector import ETFHistoricalDataCollector
from utils.config_manager import AppConfig
from utils.monitoring import MonitoredETFCollector
from utils.progress_manager import ProgressManager
from utils.logger import setup_logging
from database.connection import init_database


def create_progress_collector(config: AppConfig, logger: Any) -> 'ETFCollectorWithProgress':
    """创建带进度管理的采集器"""
    
    class ETFCollectorWithProgress(ETFHistoricalDataCollector):
        """带进度管理的ETF采集器"""
        
        def __init__(self, config_dict: Dict[str, Any], logger: Any):
            super().__init__(config_dict)
            self.progress_manager = ProgressManager()
            self.logger = logger
        
        def collect_with_resume(self, days_back: int = 30, resume: bool = False) -> Dict[str, Any]:
            """
            带恢复功能的采集
            
            Args:
                days_back: 采集最近N天的数据
                resume: 是否恢复上次会话
                
            Returns:
                采集结果统计
            """
            self.logger.info(f"开始带进度管理的ETF数据采集 - 恢复模式: {resume}")
            
            # 获取ETF列表
            etf_list = self.load_etf_list(self.config['etf_list_path'])
            etf_codes = [etf['code'] for etf in etf_list]
            
            # 初始化进度
            if resume:
                last_session = self.progress_manager.load_last_session()
                if last_session:
                    self.session_id = last_session['session_id']
                    self.logger.info(f"恢复上次会话: {self.session_id}")
                else:
                    self.logger.info("未找到上次会话，开始新会话")
            
            # 创建进度记录
            progress_data = {
                'session_id': self.session_id,
                'total_items': len(etf_codes),
                'completed_items': [],
                'failed_items': [],
                'start_time': self.start_time.isoformat(),
                'error_log': {}
            }
            
            self.progress_manager.save_progress(self.session_id, progress_data)
            self.progress_manager.save_session({
                'session_id': self.session_id,
                'session_name': f"ETF数据采集_{self.start_time.strftime('%Y%m%d_%H%M%S')}",
                'collection_type': 'historical_with_progress',
                'start_time': self.start_time.isoformat(),
                'status': 'running'
            })
            
            # 执行采集
            self._collect_with_progress(etf_codes, days_back)
            
            # 更新会话状态
            self.progress_manager.save_session({
                'session_id': self.session_id,
                'end_time': self.get_stats()['end_time'].isoformat(),
                'status': 'completed'
            })
            
            return self.get_stats()
        
        def _collect_with_progress(self, etf_codes: list, days_back: int):
            """带进度管理的采集"""
            total_count = len(etf_codes)
            
            for i, etf_code in enumerate(etf_codes):
                try:
                    # 记录进度
                    self.log_progress(i + 1, total_count, f"采集ETF: {etf_code}")
                    
                    # 验证ETF代码
                    if not self.validate_etf_code(etf_code):
                        self.logger.warning(f"无效的ETF代码: {etf_code}")
                        self.progress_manager.mark_item_failed(self.session_id, etf_code, "无效的ETF代码格式")
                        self._update_stats('skipped')
                        continue
                    
                    # 格式化ETF代码
                    formatted_code = self.format_etf_code(etf_code)
                    
                    # 采集ETF数据
                    success = self._collect_single_etf(formatted_code, days_back)
                    
                    if success:
                        self.progress_manager.mark_item_completed(self.session_id, etf_code)
                        self._update_stats('success')
                    else:
                        self.progress_manager.mark_item_failed(self.session_id, etf_code, "采集失败")
                        self._update_stats('failed')
                    
                except Exception as e:
                    self.logger.error(f"采集ETF数据异常: {etf_code}, 错误: {e}")
                    self.progress_manager.mark_item_failed(self.session_id, etf_code, str(e))
                    self._update_stats('failed')
        
        def retry_failed(self) -> Dict[str, Any]:
            """重试失败的项目"""
            self.logger.info("开始重试失败的项目")
            
            failed_items = self.progress_manager.get_failed_items(self.session_id)
            if not failed_items:
                self.logger.info("没有失败的项目需要重试")
                return self.get_stats()
            
            self.logger.info(f"找到 {len(failed_items)} 个失败项目，开始重试")
            
            # 重试失败的项目
            self._collect_with_progress(failed_items, 30)
            
            return self.get_stats()
    
    return ETFCollectorWithProgress(config.collector.__dict__, logger)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='ETF数据采集系统')
    
    parser.add_argument(
        '--mode',
        choices=['full', 'daily', 'specific', 'retry'],
        default='daily',
        help='采集模式'
    )
    
    parser.add_argument(
        '--days',
        type=int,
        default=7,
        help='采集最近N天数据'
    )
    
    parser.add_argument(
        '--codes',
        nargs='+',
        help='指定ETF代码（specific模式）'
    )
    
    parser.add_argument(
        '--concurrent',
        action='store_true',
        help='启用并发模式'
    )
    
    parser.add_argument(
        '--workers',
        type=int,
        default=3,
        help='并发线程数'
    )
    
    parser.add_argument(
        '--resume',
        action='store_true',
        help='恢复上次会话'
    )
    
    parser.add_argument(
        '--config',
        default='config/config.yaml',
        help='配置文件路径'
    )
    
    parser.add_argument(
        '--log-level',
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='日志级别'
    )
    
    args = parser.parse_args()
    
    # 设置日志
    logger_config = setup_logging(log_level=args.log_level)
    logger = logger_config.get_logger(__name__)
    
    try:
        # 加载配置
        logger.info(f"加载配置文件: {args.config}")
        config = AppConfig.from_yaml(args.config)
        
        # 验证配置
        if not config.validate():
            logger.error("配置验证失败")
            return 1
        
        # 初始化数据库
        logger.info("初始化数据库连接")
        db_manager = init_database(config.database.__dict__)
        
        # 测试数据库连接
        if not db_manager.test_connection():
            logger.error("数据库连接失败")
            return 1
        
        # 根据模式选择采集器
        if args.mode == 'full':
            # 全量历史数据采集（带进度管理）
            logger.info("开始全量历史数据采集")
            collector = create_progress_collector(config, logger)
            stats = collector.collect_with_resume(
                days_back=365*5,  # 5年数据
                resume=args.resume
            )
        
        elif args.mode == 'daily':
            # 日常增量采集（带监控）
            logger.info("开始日常增量采集")
            alert_config = config.monitoring.__dict__ if hasattr(config, 'monitoring') else None
            collector = MonitoredETFCollector(
                ETFHistoricalDataCollector(config.collector.__dict__), 
                alert_config
            )
            stats = collector.collect_with_monitoring(days_back=args.days)
        
        elif args.mode == 'specific':
            # 指定ETF采集
            if not args.codes:
                logger.error("specific模式需要指定 --codes 参数")
                return 1
            
            logger.info(f"开始采集指定ETF: {args.codes}")
            collector = ETFHistoricalDataCollector(config.collector.__dict__)
            stats = collector.collect_specific(args.codes, days_back=args.days)
        
        elif args.mode == 'retry':
            # 重试失败项
            logger.info("开始重试失败项")
            collector = create_progress_collector(config, logger)
            if collector.progress_manager.load_last_session():
                stats = collector.retry_failed()
            else:
                logger.error("没有找到失败项")
                return 1
        
        # 打印结果
        logger.info(f"{'='*60}")
        logger.info(f"✓ 采集完成")
        logger.info(f"  成功: {stats.get('success', 0)}")
        logger.info(f"  失败: {stats.get('failed', 0)}")
        logger.info(f"  总计: {stats.get('total', 0)}")
        logger.info(f"  成功率: {stats.get('success_rate', 0):.2%}")
        logger.info(f"  耗时: {stats.get('duration_seconds', 0):.1f}秒")
        logger.info(f"{'='*60}")
        
        return 0 if stats.get('failed', 0) == 0 else 1
        
    except Exception as e:
        logger.error(f"程序执行异常: {e}")
        return 1
    
    finally:
        # 清理资源
        try:
            db_manager.close()
        except:
            pass


if __name__ == "__main__":
    sys.exit(main())
