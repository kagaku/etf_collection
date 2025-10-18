#!/usr/bin/env python3
"""
akshare连接问题修复补丁
基于GitHub issue #6623的解决方案
"""

import requests
import akshare as ak
from functools import wraps
import logging
import ssl
import urllib3

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logger = logging.getLogger(__name__)

# 全局请求配置 - 模拟真实浏览器
AKSHARE_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'none',
    'Sec-Fetch-User': '?1',
    'Cache-Control': 'max-age=0',
    'sec-ch-ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"macOS"'
}

AKSHARE_COOKIES = {
    'mtp': '1',
    'nid': '0be0065e67dd9aea5c11ac8fbde7b939',
    'nid_create_time': '1753943933870',
    'p_origin': 'https%3A%2F%2Fpassport2.eastmoney.com',
    'pi': '9281396045602252%3Bh9281396045602252%3B%E8%82%A1%E5%8F%8BAhCNZz%3BE3C7hTHYKDgj3V3IeZ8JONBr7Hg4%2F1fuEf5jz6qqC8J7boGZtSozmR4F6%2F%2BmtG6RYLOWzZtNyCikfFgnzwcM36hmTb8ElCy1w7xlYCbRmF7Pm4tBBS9WLgfhvyLuM9PzQ7KRI%2FFJ7vR5FtSDJnkAZLncobVd%2BSkx%2BA1GOjWICvkUKRIGVXIgZwsZKMoP%2FjIVx8N5psxU%3Bxc9JO50oqSewCELCo5vjVZWIJ7SlIzIF9EKIvxwCj1A4HNHNWdHbN%2FOgZ2Oodqmy4P2OUUGOFaIDqOAENhA3hMAp1o10uba15n2xKCgCT%2FLvDWCuplI1JpFLyUPjyg%2B25DSe2IGZI9tpejCTym9%2BKXIrk6093Q%3D%3D',
    'qgqp_b_id': '3d09f7da5009ac1dbc3b3b33ec02f647',
    'sid': '152643016',
    'st_asi': 'delete',
    'st_inirUrl': 'https%3A%2F%2Fwww.google.com%2F',
    'st_nvi': '9CFdGZ_90th1ivirbwAsofbf3',
    'st_psi': '20251018145904973-113200301321-4047128588',
    'st_pvi': '66619175476886',
    'st_si': '42120426046293',
    'st_sn': '40',
    'st_sp': '2025-06-24%2017%3A12%3A01',
    'uidal': '9281396045602252%e8%82%a1%e5%8f%8bAhCNZz',
    'ut': 'FobyicMgeV4ukx1pWSXZAnxBybk32r0d69xMSpxbFvD6CePOOkjV7BRxNxfGFg3tfkQFggDSMsxvE7k6MY7PSt0cv2kiRszv-Tj9UJAGdvSjZCEopGDCk5aQH1p2rW8vFohH3Pw3QfLWXnb1_kasZrRok26GL-S9Z5YZAnihyUoEjUnkDuPY-umSXdfODP_YM9pZfH1XlRo1mnaKLDQysKb4qUic0BIX-tOZjS_yu-5X4hlzc3mZ_ufOe0HMtCnmb_Bs05ETFnUntYnaI4yhUG51ZvnPkwjY',
    'vtpst': '|',
    'websitepoptg_api_time': '1760668616894'
}

# 存储原始的requests.get函数
_original_get = requests.get
_original_session_get = requests.Session.get

def patched_get(*args, **kwargs):
    """
    补丁版本的requests.get，自动添加headers和cookies
    """
    import time
    import random
    
    # 添加headers
    if 'headers' not in kwargs:
        kwargs['headers'] = {}
    kwargs['headers'].update(AKSHARE_HEADERS)
    
    # 添加cookies
    if 'cookies' not in kwargs:
        kwargs['cookies'] = AKSHARE_COOKIES
    
    # 设置超时
    if 'timeout' not in kwargs:
        kwargs['timeout'] = 30
    
    # 禁用SSL验证
    if 'verify' not in kwargs:
        kwargs['verify'] = False
    
    # 禁用代理
    if 'proxies' not in kwargs:
        kwargs['proxies'] = {'http': None, 'https': None}
    
    # 添加较长的随机延迟避免限流（根据issue #6623，即使10秒也会被限流）
    time.sleep(random.uniform(2.0, 4.0))
    
    # 重试机制 - 增加重试次数和等待时间
    max_retries = 5
    for attempt in range(max_retries):
        try:
            response = _original_get(*args, **kwargs)
            return response
        except Exception as e:
            logger.warning(f"请求失败 (尝试 {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                # 更长的指数退避，基础延迟从3秒开始
                wait_time = (3 ** attempt) + random.uniform(1, 3)
                logger.info(f"等待 {wait_time:.2f} 秒后重试...")
                time.sleep(wait_time)
            else:
                raise

def patched_session_get(self, *args, **kwargs):
    """
    补丁版本的Session.get
    """
    import time
    import random
    
    # 添加headers
    if 'headers' not in kwargs:
        kwargs['headers'] = {}
    kwargs['headers'].update(AKSHARE_HEADERS)
    
    # 添加cookies
    if 'cookies' not in kwargs:
        kwargs['cookies'] = AKSHARE_COOKIES
    
    # 设置超时
    if 'timeout' not in kwargs:
        kwargs['timeout'] = 30
    
    # 禁用SSL验证
    if 'verify' not in kwargs:
        kwargs['verify'] = False
    
    # 禁用代理
    if 'proxies' not in kwargs:
        kwargs['proxies'] = {'http': None, 'https': None}
    
    # 添加较长的随机延迟避免限流（根据issue #6623，即使10秒也会被限流）
    time.sleep(random.uniform(2.0, 4.0))
    
    # 重试机制 - 增加重试次数和等待时间
    max_retries = 5
    for attempt in range(max_retries):
        try:
            response = _original_session_get(self, *args, **kwargs)
            return response
        except Exception as e:
            logger.warning(f"Session请求失败 (尝试 {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                # 更长的指数退避，基础延迟从3秒开始
                wait_time = (3 ** attempt) + random.uniform(1, 3)
                logger.info(f"等待 {wait_time:.2f} 秒后重试...")
                time.sleep(wait_time)
            else:
                raise

def apply_akshare_patch():
    """
    应用akshare补丁
    """
    # 替换requests.get
    requests.get = patched_get
    
    # 替换Session.get
    requests.Session.get = patched_session_get
    
    # 设置SSL上下文
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    
    # 设置akshare配置
    try:
        cookie_string = "; ".join([f"{k}={v}" for k, v in AKSHARE_COOKIES.items()])
        ak.set_config(
            cookie=cookie_string,
            user_agent=AKSHARE_HEADERS['User-Agent'],
            timeout=30,
            retry=3,
            retry_wait=2
        )
        logger.info("✓ akshare补丁应用成功")
    except Exception as e:
        logger.warning(f"akshare配置设置失败: {e}")

def remove_akshare_patch():
    """
    移除akshare补丁
    """
    requests.get = _original_get
    requests.Session.get = _original_session_get
    logger.info("✓ akshare补丁已移除")

def test_patch():
    """
    测试补丁是否生效
    """
    try:
        apply_akshare_patch()
        
        # 测试简单接口
        df = ak.fund_name_em()
        
        if df is not None and not df.empty:
            logger.info(f"✓ 补丁测试成功: {len(df)}条记录")
            return True
        else:
            logger.warning("✗ 补丁测试失败: 返回空数据")
            return False
            
    except Exception as e:
        logger.error(f"✗ 补丁测试失败: {e}")
        return False
    finally:
        remove_akshare_patch()

if __name__ == "__main__":
    # 测试补丁
    logging.basicConfig(level=logging.INFO)
    success = test_patch()
    
    if success:
        print("🎉 akshare补丁测试成功！")
    else:
        print("⚠️ akshare补丁测试失败")
