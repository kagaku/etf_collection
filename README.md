# ETF数据采集系统

## 项目简介

ETF数据采集系统是一个用于自动采集ETF（交易所交易基金）历史数据的Python应用程序。系统支持多种采集模式，包括日常增量采集、全量历史数据采集、指定ETF采集等，并提供完善的监控、告警和进度管理功能。

## 主要特性

- 🚀 **多种采集模式**: 支持日常、全量、指定ETF等多种采集模式
- 📊 **数据完整性**: 采集ETF基本信息和价格数据
- 🔄 **断点续传**: 支持采集中断后恢复，避免重复采集
- 📈 **进度管理**: 实时显示采集进度，支持失败重试
- 🚨 **监控告警**: 支持邮件告警，及时发现采集异常
- 🗄️ **数据库存储**: 使用PostgreSQL存储采集数据
- 📝 **详细日志**: 完整的操作日志和错误记录
- ⚙️ **灵活配置**: 支持统一配置文件

## 项目结构

```
etf_collection_system/
├── main.py                    # 主程序入口
├── requirements.txt           # Python依赖
├── config/                    # 配置文件
│   ├── config.yaml           # 主配置文件
│   └── env.example           # 环境变量模板
├── collectors/               # 数据采集模块
│   ├── base.py              # 基础采集器
│   ├── etf_collector.py     # ETF采集器
│   ├── data_fetcher.py      # 数据获取器
│   └── repository.py        # 数据访问层
├── database/                # 数据库模块
│   ├── connection.py        # 数据库连接
│   ├── models.py           # 数据模型
│   └── migrations/         # 数据库迁移
├── utils/                   # 工具模块
│   ├── config_manager.py   # 配置管理
│   ├── logger.py          # 日志配置
│   ├── monitoring.py      # 监控告警
│   ├── progress_manager.py # 进度管理
│   └── validators.py      # 数据验证
├── scripts/                # 脚本工具
│   └── generate_report.py  # 生成报告
├── tests/                  # 测试模块
├── docs/                   # 文档
├── logs/                   # 日志文件
├── input/                  # 输入数据
└── output/                 # 输出数据
```

## 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone <repository-url>
cd etf_collection_system

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 数据库配置

```bash
# 安装PostgreSQL
# Ubuntu/Debian
sudo apt-get install postgresql postgresql-contrib

# CentOS/RHEL
sudo yum install postgresql postgresql-server

# 创建数据库
sudo -u postgres createdb etf_db

# 创建用户
sudo -u postgres psql
CREATE USER etf_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE etf_db TO etf_user;
\q
```

### 3. 配置文件

复制环境变量模板并配置：

```bash
cp env.example .env
# 编辑.env文件，设置数据库连接信息
```

### 4. 准备ETF列表

将ETF列表文件放置在 `input/list/fund_list_all_etf.csv`，格式如下：

```csv
code,name,market
510300,沪深300ETF,上海
159919,沪深300ETF,深圳
510500,中证500ETF,上海
```

### 5. 初始化数据库

```bash
# 创建数据库表
python -c "
from database.connection import init_database
from utils.config_manager import AppConfig

config = AppConfig.from_yaml('config/config.yaml')
db_manager = init_database(config.database.__dict__)
db_manager.create_tables()
print('数据库表创建成功')
"
```

### 6. 运行采集

```bash
# 日常采集（最近7天数据）
python main.py --mode daily --days 7

# 全量历史数据采集
python main.py --mode full --days 1825

# 指定ETF采集
python main.py --mode specific --codes 510300 159919 --days 30

# 重试失败项
python main.py --mode retry
```

## 使用说明

### 命令行参数

```bash
python main.py [选项]

选项:
  --mode {full,daily,specific,retry}
                        采集模式 (默认: daily)
  --days DAYS           采集最近N天数据 (默认: 7)
  --codes CODES [CODES ...]
                        指定ETF代码（specific模式）
  --concurrent          启用并发模式
  --workers WORKERS     并发线程数 (默认: 3)
  --resume              恢复上次会话
  --config CONFIG       配置文件路径 (默认: config/config.yaml)
  --log-level {DEBUG,INFO,WARNING,ERROR}
                        日志级别 (默认: INFO)
```

### 采集模式说明

#### 1. 日常模式 (daily)
- 适用于每日定时采集
- 采集最近N天的增量数据
- 支持监控告警

```bash
python main.py --mode daily --days 3
```

#### 2. 全量模式 (full)
- 适用于历史数据补全
- 采集大量历史数据
- 支持断点续传

```bash
python main.py --mode full --days 1825 --resume
```

#### 3. 指定模式 (specific)
- 适用于特定ETF数据采集
- 可指定多个ETF代码
- 灵活的数据范围

```bash
python main.py --mode specific --codes 510300 159919 --days 30
```

#### 4. 重试模式 (retry)
- 重试上次采集失败的项目
- 自动识别失败项
- 避免重复采集

```bash
python main.py --mode retry
```

## 定时任务

### Linux Crontab

```bash
# 编辑crontab
crontab -e

# 添加定时任务
# 每个工作日18:00执行日常采集
0 18 * * 1-5 cd /path/to/etf_collection_system && python main.py --mode daily --days 7

# 每周日凌晨2:00执行全量检查
0 2 * * 0 cd /path/to/etf_collection_system && python main.py --mode full --days 30
```

### Windows 任务计划程序

1. 打开"任务计划程序"
2. 创建基本任务
3. 设置触发器（每日/每周）
4. 设置操作：启动程序
   - 程序：`python`
   - 参数：`main.py --mode daily --days 7`
   - 起始于：`C:\path\to\etf_collection_system`

## 监控告警

### 邮件告警配置

1. 在 `.env` 文件中配置邮件信息：

```bash
# 告警配置
ALERT_EMAIL_ENABLED=true
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password
RECEIVER_EMAILS=admin@example.com,dev@example.com
```

2. 在配置文件中启用告警：

```yaml
monitoring:
  enable_alerts: true
  enable_email: true
  alert_thresholds:
    max_failure_rate: 0.1
    max_duration_minutes: 30
```

### 告警阈值

- `max_failure_rate`: 最大失败率（默认10%）
- `max_duration_minutes`: 最大执行时间（默认30分钟）

## 数据模型

### ETF基本信息表 (etf_info)
- 存储ETF的基本信息
- 包括代码、名称、市场、管理人等信息

### ETF价格数据表 (etf_price)
- 存储ETF的日度价格数据
- 包括开盘价、收盘价、成交量等

### 采集日志表 (collection_log)
- 记录每次采集的详细日志
- 包括成功/失败状态、错误信息等

## 故障排查

### 常见问题

#### 1. 数据库连接失败
```bash
# 检查数据库服务状态
sudo systemctl status postgresql

# 检查连接配置
python -c "
from database.connection import init_database
from utils.config_manager import AppConfig
config = AppConfig.from_yaml('config/config.yaml')
db_manager = init_database(config.database.__dict__)
print('连接测试:', db_manager.test_connection())
"
```

#### 2. ETF列表文件不存在
```bash
# 检查文件路径
ls -la input/list/fund_list_all_etf.csv

# 创建示例文件
mkdir -p input/list
echo "code,name,market" > input/list/fund_list_all_etf.csv
echo "510300,沪深300ETF,上海" >> input/list/fund_list_all_etf.csv
```

#### 3. 数据源连接失败
```bash
# 测试akshare连接
python -c "
import akshare as ak
try:
    df = ak.fund_etf_basic_info_em()
    print('数据源连接正常')
except Exception as e:
    print(f'数据源连接失败: {e}')
"
```

### 日志查看

```bash
# 查看主日志
tail -f logs/etf_collector.log

# 查看错误日志
tail -f logs/error.log

# 查看特定会话日志
grep "session_20231201_143000" logs/etf_collector.log
```

## 开发指南

### 项目结构

```
etf_collection_system/
├── config/                 # 配置文件
├── database/              # 数据库相关
├── collectors/            # 采集器模块
├── utils/                 # 工具模块
├── input/                 # 输入文件
├── output/                # 输出目录
├── logs/                  # 日志目录
├── scripts/               # 脚本目录
├── tests/                 # 测试目录
├── docs/                  # 文档目录
├── requirements.txt       # 依赖文件
└── main.py               # 主程序入口
```

### 添加新的数据源

1. 在 `collectors/data_fetcher.py` 中添加新的获取方法
2. 在 `collectors/etf_collector.py` 中集成新方法
3. 更新数据模型（如需要）
4. 添加相应的测试

### 扩展监控功能

1. 在 `utils/monitoring.py` 中添加新的告警规则
2. 实现新的告警方式（如钉钉、企业微信等）
3. 更新配置文件支持新功能

## 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

## 贡献指南

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 Issue
- 发送邮件至 [your-email@example.com]
- 项目主页: [project-url]

---

**注意**: 使用本系统前请确保遵守相关数据使用协议和法律法规。
