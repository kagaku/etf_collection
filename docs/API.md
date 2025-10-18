# API文档

## 概述

ETF数据采集系统提供了丰富的API接口，支持程序化调用和数据查询。

## 核心类

### ETFHistoricalDataCollector

ETF历史数据采集器，负责从数据源获取ETF数据。

#### 方法

##### `__init__(config: Dict[str, Any])`
初始化采集器

**参数:**
- `config`: 采集器配置字典

##### `collect(etf_codes: Optional[List[str]] = None, days_back: int = 30) -> Dict[str, Any]`
执行ETF数据采集

**参数:**
- `etf_codes`: ETF代码列表，None表示采集所有ETF
- `days_back`: 采集最近N天的数据

**返回:**
- 采集结果统计字典

##### `collect_specific(etf_codes: List[str], days_back: int = 30) -> Dict[str, Any]`
采集指定ETF的数据

**参数:**
- `etf_codes`: ETF代码列表
- `days_back`: 采集最近N天的数据

**返回:**
- 采集结果统计字典

##### `collect_daily(days_back: int = 7) -> Dict[str, Any]`
日常增量采集

**参数:**
- `days_back`: 采集最近N天的数据

**返回:**
- 采集结果统计字典

### DataFetcher

数据获取器，负责从akshare获取ETF数据。

#### 方法

##### `fetch_etf_price_data(etf_code: str, days_back: int = 30) -> Optional[pd.DataFrame]`
获取ETF价格数据

**参数:**
- `etf_code`: ETF代码
- `days_back`: 获取最近N天的数据

**返回:**
- ETF价格数据DataFrame

##### `fetch_etf_info(etf_code: str) -> Optional[Dict[str, Any]]`
获取ETF基本信息

**参数:**
- `etf_code`: ETF代码

**返回:**
- ETF基本信息字典

### ETFRepository

数据访问层，负责数据库操作。

#### 方法

##### `save_etf_info(etf_info: Dict[str, Any]) -> bool`
保存ETF基本信息

**参数:**
- `etf_info`: ETF信息字典

**返回:**
- 是否保存成功

##### `save_etf_prices(etf_code: str, price_data: List[Dict[str, Any]]) -> int`
保存ETF价格数据

**参数:**
- `etf_code`: ETF代码
- `price_data`: 价格数据列表

**返回:**
- 保存的记录数

##### `get_etf_info(etf_code: str) -> Optional[Dict[str, Any]]`
获取ETF基本信息

**参数:**
- `etf_code`: ETF代码

**返回:**
- ETF信息字典

##### `get_etf_latest_price(etf_code: str) -> Optional[Dict[str, Any]]`
获取ETF最新价格

**参数:**
- `etf_code`: ETF代码

**返回:**
- 最新价格信息

### ProgressManager

进度管理器，负责采集进度跟踪。

#### 方法

##### `save_progress(session_id: str, progress_data: Dict[str, Any])`
保存进度

**参数:**
- `session_id`: 会话ID
- `progress_data`: 进度数据

##### `load_progress(session_id: str) -> Optional[Dict[str, Any]]`
加载进度

**参数:**
- `session_id`: 会话ID

**返回:**
- 进度数据

##### `get_failed_items(session_id: str) -> List[str]`
获取失败的项目

**参数:**
- `session_id`: 会话ID

**返回:**
- 失败的ETF代码列表

### AlertManager

告警管理器，负责监控和告警。

#### 方法

##### `check_thresholds(stats: Dict[str, Any]) -> List[str]`
检查告警阈值

**参数:**
- `stats`: 统计信息

**返回:**
- 告警消息列表

##### `send_alert(alerts: List[str], stats: Dict[str, Any])`
发送告警

**参数:**
- `alerts`: 告警消息列表
- `stats`: 统计信息

## 使用示例

### 基本采集

```python
from collectors.etf_collector import ETFHistoricalDataCollector
from utils.config_manager import AppConfig

# 加载配置
config = AppConfig.from_yaml('config/config.yaml')

# 创建采集器
collector = ETFHistoricalDataCollector(config.collector.__dict__)

# 执行采集
stats = collector.collect(days_back=30)
print(f"采集完成: {stats}")
```

### 指定ETF采集

```python
# 采集指定ETF
etf_codes = ['510300', '159919']
stats = collector.collect_specific(etf_codes, days_back=7)
```

### 带监控的采集

```python
from utils.monitoring import MonitoredETFCollector

# 创建带监控的采集器
monitored_collector = MonitoredETFCollector(
    collector, 
    config.monitoring.__dict__
)

# 执行带监控的采集
stats = monitored_collector.collect_with_monitoring(days_back=7)
```

### 进度管理

```python
from utils.progress_manager import ProgressManager

# 创建进度管理器
progress_manager = ProgressManager()

# 保存进度
progress_data = {
    'session_id': 'session_001',
    'total_items': 100,
    'completed_items': ['510300', '159919'],
    'failed_items': ['510500']
}
progress_manager.save_progress('session_001', progress_data)

# 加载进度
progress = progress_manager.load_progress('session_001')
print(f"进度: {progress}")
```

### 数据查询

```python
from database.connection import get_database_manager
from database.models import ETFInfo, ETFPrice

# 获取数据库管理器
db_manager = get_database_manager()

with db_manager.get_session() as session:
    # 查询ETF信息
    etf_info = session.query(ETFInfo).filter(
        ETFInfo.code == '510300'
    ).first()
    
    # 查询最新价格
    latest_price = session.query(ETFPrice).filter(
        ETFPrice.etf_code == '510300'
    ).order_by(ETFPrice.trade_date.desc()).first()
```

## 错误处理

### 常见异常

- `ValueError`: 配置验证失败
- `ConnectionError`: 数据库连接失败
- `DataFetchError`: 数据获取失败
- `ValidationError`: 数据验证失败

### 异常处理示例

```python
try:
    collector = ETFHistoricalDataCollector(config.collector.__dict__)
    stats = collector.collect(days_back=30)
except ValueError as e:
    print(f"配置错误: {e}")
except ConnectionError as e:
    print(f"连接错误: {e}")
except Exception as e:
    print(f"未知错误: {e}")
```

## 扩展开发

### 添加新的数据源

1. 继承 `BaseCollector` 类
2. 实现 `collect` 方法
3. 添加数据验证逻辑
4. 编写单元测试

### 自定义告警规则

1. 继承 `AlertManager` 类
2. 重写 `check_thresholds` 方法
3. 实现自定义告警逻辑
4. 更新配置文件

### 添加新的数据模型

1. 在 `database/models.py` 中定义新模型
2. 创建数据库迁移脚本
3. 更新 `ETFRepository` 类
4. 添加相应的测试
