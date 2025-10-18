"""
进度管理器
"""

import json
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ProgressManager:
    """进度管理器"""
    
    def __init__(self, progress_dir: str = "output/progress"):
        """
        初始化进度管理器
        
        Args:
            progress_dir: 进度文件目录
        """
        self.progress_dir = progress_dir
        self.progress_file = os.path.join(progress_dir, "collection_progress.json")
        self.session_file = os.path.join(progress_dir, "last_session.json")
        
        # 确保目录存在
        os.makedirs(progress_dir, exist_ok=True)
    
    def save_progress(self, session_id: str, progress_data: Dict[str, Any]):
        """
        保存进度
        
        Args:
            session_id: 会话ID
            progress_data: 进度数据
        """
        try:
            progress_data['last_updated'] = datetime.now().isoformat()
            
            # 读取现有进度
            all_progress = self._load_all_progress()
            all_progress[session_id] = progress_data
            
            # 保存进度
            with open(self.progress_file, 'w', encoding='utf-8') as f:
                json.dump(all_progress, f, ensure_ascii=False, indent=2)
            
            logger.info(f"进度保存成功: {session_id}")
            
        except Exception as e:
            logger.error(f"保存进度失败: {e}")
    
    def load_progress(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        加载进度
        
        Args:
            session_id: 会话ID
            
        Returns:
            进度数据
        """
        try:
            all_progress = self._load_all_progress()
            return all_progress.get(session_id)
            
        except Exception as e:
            logger.error(f"加载进度失败: {e}")
            return None
    
    def save_session(self, session_data: Dict[str, Any]):
        """
        保存会话信息
        
        Args:
            session_data: 会话数据
        """
        try:
            session_data['last_updated'] = datetime.now().isoformat()
            
            with open(self.session_file, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, ensure_ascii=False, indent=2)
            
            logger.info("会话信息保存成功")
            
        except Exception as e:
            logger.error(f"保存会话信息失败: {e}")
    
    def load_last_session(self) -> Optional[Dict[str, Any]]:
        """
        加载上次会话
        
        Returns:
            会话数据
        """
        try:
            if os.path.exists(self.session_file):
                with open(self.session_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return None
            
        except Exception as e:
            logger.error(f"加载上次会话失败: {e}")
            return None
    
    def get_failed_items(self, session_id: str) -> List[str]:
        """
        获取失败的项目
        
        Args:
            session_id: 会话ID
            
        Returns:
            失败的ETF代码列表
        """
        try:
            progress = self.load_progress(session_id)
            if progress:
                return progress.get('failed_items', [])
            return []
            
        except Exception as e:
            logger.error(f"获取失败项目失败: {e}")
            return []
    
    def mark_item_completed(self, session_id: str, etf_code: str):
        """
        标记项目完成
        
        Args:
            session_id: 会话ID
            etf_code: ETF代码
        """
        try:
            progress = self.load_progress(session_id)
            if progress:
                # 从失败列表中移除
                failed_items = progress.get('failed_items', [])
                if etf_code in failed_items:
                    failed_items.remove(etf_code)
                    progress['failed_items'] = failed_items
                
                # 添加到完成列表
                completed_items = progress.get('completed_items', [])
                if etf_code not in completed_items:
                    completed_items.append(etf_code)
                    progress['completed_items'] = completed_items
                
                # 更新统计
                progress['success_count'] = len(completed_items)
                progress['failed_count'] = len(failed_items)
                
                self.save_progress(session_id, progress)
            
        except Exception as e:
            logger.error(f"标记项目完成失败: {e}")
    
    def mark_item_failed(self, session_id: str, etf_code: str, error_message: str = ""):
        """
        标记项目失败
        
        Args:
            session_id: 会话ID
            etf_code: ETF代码
            error_message: 错误信息
        """
        try:
            progress = self.load_progress(session_id)
            if progress:
                # 添加到失败列表
                failed_items = progress.get('failed_items', [])
                if etf_code not in failed_items:
                    failed_items.append(etf_code)
                    progress['failed_items'] = failed_items
                
                # 记录错误信息
                error_log = progress.get('error_log', {})
                error_log[etf_code] = error_message
                progress['error_log'] = error_log
                
                # 更新统计
                progress['failed_count'] = len(failed_items)
                
                self.save_progress(session_id, progress)
            
        except Exception as e:
            logger.error(f"标记项目失败失败: {e}")
    
    def get_progress_summary(self, session_id: str) -> Dict[str, Any]:
        """
        获取进度摘要
        
        Args:
            session_id: 会话ID
            
        Returns:
            进度摘要
        """
        try:
            progress = self.load_progress(session_id)
            if progress:
                total_items = progress.get('total_items', 0)
                completed_items = len(progress.get('completed_items', []))
                failed_items = len(progress.get('failed_items', []))
                
                return {
                    'session_id': session_id,
                    'total_items': total_items,
                    'completed_items': completed_items,
                    'failed_items': failed_items,
                    'progress_percentage': (completed_items / max(total_items, 1)) * 100,
                    'start_time': progress.get('start_time'),
                    'last_updated': progress.get('last_updated')
                }
            return {}
            
        except Exception as e:
            logger.error(f"获取进度摘要失败: {e}")
            return {}
    
    def cleanup_old_progress(self, days_to_keep: int = 7):
        """
        清理旧的进度文件
        
        Args:
            days_to_keep: 保留天数
        """
        try:
            import time
            
            cutoff_time = time.time() - (days_to_keep * 24 * 60 * 60)
            
            # 清理进度文件
            if os.path.exists(self.progress_file):
                file_time = os.path.getmtime(self.progress_file)
                if file_time < cutoff_time:
                    os.remove(self.progress_file)
                    logger.info("清理旧进度文件")
            
            # 清理会话文件
            if os.path.exists(self.session_file):
                file_time = os.path.getmtime(self.session_file)
                if file_time < cutoff_time:
                    os.remove(self.session_file)
                    logger.info("清理旧会话文件")
            
        except Exception as e:
            logger.error(f"清理旧进度文件失败: {e}")
    
    def _load_all_progress(self) -> Dict[str, Any]:
        """加载所有进度数据"""
        if os.path.exists(self.progress_file):
            with open(self.progress_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}

