#!/usr/bin/env python3
"""
生成采集报告脚本
"""

import sys
import os
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.connection import get_database_manager
from database.models import CollectionSession, CollectionLog, ETFInfo, ETFPrice
from sqlalchemy import func, desc


def generate_report():
    """生成采集报告"""
    print(f"开始生成采集报告 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # 获取数据库管理器
        db_manager = get_database_manager()
        
        with db_manager.get_session() as session:
            # 获取最近7天的采集会话
            cutoff_date = datetime.now() - timedelta(days=7)
            
            sessions = session.query(CollectionSession).filter(
                CollectionSession.start_time >= cutoff_date
            ).order_by(desc(CollectionSession.start_time)).all()
            
            # 生成报告数据
            report_data = {
                'report_time': datetime.now().isoformat(),
                'period': '最近7天',
                'sessions': [],
                'summary': {
                    'total_sessions': len(sessions),
                    'successful_sessions': 0,
                    'failed_sessions': 0,
                    'total_etfs': 0,
                    'successful_etfs': 0,
                    'failed_etfs': 0
                }
            }
            
            # 处理每个会话
            for session_obj in sessions:
                session_data = {
                    'session_id': session_obj.session_id,
                    'session_name': session_obj.session_name,
                    'collection_type': session_obj.collection_type,
                    'start_time': session_obj.start_time.isoformat(),
                    'end_time': session_obj.end_time.isoformat() if session_obj.end_time else None,
                    'status': session_obj.status,
                    'total_etfs': session_obj.total_etfs,
                    'success_count': session_obj.success_count,
                    'failed_count': session_obj.failed_count
                }
                
                report_data['sessions'].append(session_data)
                
                # 更新汇总统计
                if session_obj.status == 'completed':
                    report_data['summary']['successful_sessions'] += 1
                else:
                    report_data['summary']['failed_sessions'] += 1
                
                report_data['summary']['total_etfs'] += session_obj.total_etfs or 0
                report_data['summary']['successful_etfs'] += session_obj.success_count or 0
                report_data['summary']['failed_etfs'] += session_obj.failed_count or 0
            
            # 计算成功率
            if report_data['summary']['total_etfs'] > 0:
                report_data['summary']['success_rate'] = (
                    report_data['summary']['successful_etfs'] / 
                    report_data['summary']['total_etfs']
                )
            else:
                report_data['summary']['success_rate'] = 0
            
            # 获取ETF统计信息
            etf_count = session.query(ETFInfo).count()
            latest_price_count = session.query(ETFPrice).count()
            
            report_data['summary']['total_etfs_in_db'] = etf_count
            report_data['summary']['total_price_records'] = latest_price_count
            
            # 保存报告
            report_file = f"output/reports/collection_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            os.makedirs(os.path.dirname(report_file), exist_ok=True)
            
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, ensure_ascii=False, indent=2)
            
            # 打印报告摘要
            print("\n" + "="*60)
            print("ETF数据采集报告")
            print("="*60)
            print(f"报告时间: {report_data['report_time']}")
            print(f"统计周期: {report_data['period']}")
            print(f"采集会话: {report_data['summary']['total_sessions']}个")
            print(f"成功会话: {report_data['summary']['successful_sessions']}个")
            print(f"失败会话: {report_data['summary']['failed_sessions']}个")
            print(f"总ETF数: {report_data['summary']['total_etfs']}个")
            print(f"成功ETF: {report_data['summary']['successful_etfs']}个")
            print(f"失败ETF: {report_data['summary']['failed_etfs']}个")
            print(f"成功率: {report_data['summary']['success_rate']:.2%}")
            print(f"数据库ETF数: {report_data['summary']['total_etfs_in_db']}个")
            print(f"价格记录数: {report_data['summary']['total_price_records']}条")
            print("="*60)
            print(f"报告已保存到: {report_file}")
            
            return 0
            
    except Exception as e:
        print(f"生成报告失败: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(generate_report())

