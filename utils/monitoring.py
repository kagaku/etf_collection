"""
监控与告警
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import logging
import os

logger = logging.getLogger(__name__)


class AlertManager:
    """告警管理器"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化告警管理器
        
        Args:
            config: 告警配置
        """
        self.config = config or {}
        self.enable_alerts = self.config.get('enable_alerts', False)
        self.enable_email = self.config.get('enable_email', False)
        self.smtp_host = self.config.get('smtp_host', 'smtp.gmail.com')
        self.smtp_port = self.config.get('smtp_port', 587)
        self.alert_thresholds = self.config.get('alert_thresholds', {})
        
        # 从环境变量获取邮件配置
        self.sender_email = os.getenv('SENDER_EMAIL', '')
        self.sender_password = os.getenv('SENDER_PASSWORD', '')
        self.receiver_emails = os.getenv('RECEIVER_EMAILS', '').split(',')
    
    def check_thresholds(self, stats: Dict[str, Any]) -> List[str]:
        """
        检查告警阈值
        
        Args:
            stats: 统计信息
            
        Returns:
            告警消息列表
        """
        alerts = []
        
        if not self.enable_alerts:
            return alerts
        
        try:
            # 检查失败率
            max_failure_rate = self.alert_thresholds.get('max_failure_rate', 0.1)
            if stats.get('failed', 0) > 0:
                failure_rate = stats['failed'] / max(stats.get('total', 1), 1)
                if failure_rate > max_failure_rate:
                    alerts.append(f"失败率过高: {failure_rate:.2%} > {max_failure_rate:.2%}")
            
            # 检查执行时间
            max_duration_minutes = self.alert_thresholds.get('max_duration_minutes', 30)
            duration_seconds = stats.get('duration_seconds', 0)
            if duration_seconds > max_duration_minutes * 60:
                alerts.append(f"执行时间过长: {duration_seconds/60:.1f}分钟 > {max_duration_minutes}分钟")
            
            # 检查成功率
            success_rate = stats.get('success_rate', 0)
            if success_rate < 0.8:  # 成功率低于80%
                alerts.append(f"成功率过低: {success_rate:.2%}")
            
        except Exception as e:
            logger.error(f"检查告警阈值失败: {e}")
        
        return alerts
    
    def send_alert(self, alerts: List[str], stats: Dict[str, Any]):
        """
        发送告警
        
        Args:
            alerts: 告警消息列表
            stats: 统计信息
        """
        if not alerts:
            return
        
        logger.warning(f"触发告警: {len(alerts)}个")
        
        # 发送邮件告警
        if self.enable_email and self.sender_email and self.receiver_emails:
            self._send_email_alert(alerts, stats)
        
        # 记录告警日志
        self._log_alerts(alerts, stats)
    
    def _send_email_alert(self, alerts: List[str], stats: Dict[str, Any]):
        """发送邮件告警"""
        try:
            # 创建邮件内容
            subject = f"ETF数据采集告警 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            
            body = self._create_email_body(alerts, stats)
            
            # 创建邮件
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = ', '.join(self.receiver_emails)
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
            
            # 发送邮件
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.sender_email, self.sender_password)
            
            text = msg.as_string()
            server.sendmail(self.sender_email, self.receiver_emails, text)
            server.quit()
            
            logger.info("邮件告警发送成功")
            
        except Exception as e:
            logger.error(f"发送邮件告警失败: {e}")
    
    def _create_email_body(self, alerts: List[str], stats: Dict[str, Any]) -> str:
        """创建邮件正文"""
        body = f"""
ETF数据采集系统告警

告警时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
会话ID: {stats.get('session_id', 'unknown')}

告警信息:
"""
        
        for i, alert in enumerate(alerts, 1):
            body += f"{i}. {alert}\n"
        
        body += f"""
采集统计:
- 总数量: {stats.get('total', 0)}
- 成功: {stats.get('success', 0)}
- 失败: {stats.get('failed', 0)}
- 成功率: {stats.get('success_rate', 0):.2%}
- 执行时间: {stats.get('duration_seconds', 0):.1f}秒

请及时检查系统状态。

---
ETF数据采集系统
        """
        
        return body
    
    def _log_alerts(self, alerts: List[str], stats: Dict[str, Any]):
        """记录告警日志"""
        try:
            alert_log = {
                'timestamp': datetime.now().isoformat(),
                'session_id': stats.get('session_id', 'unknown'),
                'alerts': alerts,
                'stats': stats
            }
            
            # 这里可以将告警日志写入数据库或文件
            logger.warning(f"告警记录: {alert_log}")
            
        except Exception as e:
            logger.error(f"记录告警日志失败: {e}")


class MonitoredETFCollector:
    """带监控的ETF采集器"""
    
    def __init__(self, collector, alert_config: Optional[Dict[str, Any]] = None):
        """
        初始化监控采集器
        
        Args:
            collector: ETF采集器实例
            alert_config: 告警配置
        """
        self.collector = collector
        self.alert_manager = AlertManager(alert_config)
    
    def collect_with_monitoring(self, *args, **kwargs) -> Dict[str, Any]:
        """
        带监控的采集
        
        Args:
            *args: 采集器参数
            **kwargs: 采集器关键字参数
            
        Returns:
            采集结果统计
        """
        logger.info("开始带监控的ETF数据采集")
        
        try:
            # 执行采集
            stats = self.collector.collect(*args, **kwargs)
            
            # 检查告警阈值
            alerts = self.alert_manager.check_thresholds(stats)
            
            # 发送告警
            if alerts:
                self.alert_manager.send_alert(alerts, stats)
            
            logger.info("带监控的ETF数据采集完成")
            return stats
            
        except Exception as e:
            logger.error(f"带监控的采集失败: {e}")
            
            # 发送异常告警
            error_alerts = [f"采集异常: {str(e)}"]
            error_stats = {
                'session_id': getattr(self.collector, 'session_id', 'unknown'),
                'total': 0,
                'success': 0,
                'failed': 1,
                'success_rate': 0,
                'duration_seconds': 0
            }
            
            self.alert_manager.send_alert(error_alerts, error_stats)
            raise
    
    def test_monitoring(self) -> bool:
        """测试监控功能"""
        try:
            # 创建测试统计
            test_stats = {
                'session_id': 'test_session',
                'total': 100,
                'success': 50,
                'failed': 50,
                'success_rate': 0.5,
                'duration_seconds': 1800
            }
            
            # 检查告警阈值
            alerts = self.alert_manager.check_thresholds(test_stats)
            
            logger.info(f"监控测试完成，发现 {len(alerts)} 个告警")
            return True
            
        except Exception as e:
            logger.error(f"监控测试失败: {e}")
            return False

