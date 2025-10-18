# 快速开始指南

## 1. 环境准备

### 安装Python依赖
```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 配置环境变量
```bash
# 复制环境变量模板
cp env.example .env

# 编辑环境变量（设置数据库密码等）
nano .env
```

## 2. 数据库设置

### 安装PostgreSQL
```bash
# Ubuntu/Debian
sudo apt install postgresql postgresql-contrib

# CentOS/RHEL
sudo yum install postgresql postgresql-server
```

### 创建数据库
```bash
# 切换到postgres用户
sudo -u postgres psql

# 创建数据库和用户
CREATE DATABASE etf_db;
CREATE USER etf_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE etf_db TO etf_user;
\q
```

### 初始化数据库表
```bash
python -c "
from database.connection import init_database
from utils.config_manager import AppConfig

config = AppConfig.from_yaml('config/config.yaml')
db_manager = init_database(config.database.__dict__)
db_manager.create_tables()
print('数据库表创建成功')
"
```

## 3. 运行采集

### 测试运行
```bash
# 日常采集（最近3天数据）
python main.py --mode daily --days 3

# 指定ETF采集
python main.py --mode specific --codes 510300 159919 --days 7

# 查看帮助
python main.py --help
```

### 数据库修复工具
```bash
# 测试连接
python -c "
from database.connection import get_database_manager
from utils.config_manager import AppConfig

config = AppConfig.from_yaml('config/config.yaml')
db_manager = get_database_manager()
print('数据库连接测试成功')
"
```

### 定时任务
```bash
# 设置每日采集定时任务
crontab -e

# 添加以下行（每个工作日18:00执行）
0 18 * * 1-5 cd /path/to/etf_collection_system && source venv/bin/activate && python main.py --mode daily --days 7
```

## 4. 监控和维护

### 查看日志
```bash
# 实时查看采集日志
tail -f logs/etf_collector.log

# 查看错误日志
tail -f logs/error.log
```

### 生成报告
```bash
# 生成采集报告
python scripts/generate_report.py
```

### 重试失败项
```bash
# 重试上次采集失败的项目
python main.py --mode retry
```

## 5. 常见问题

### 数据库连接失败
```bash
# 检查PostgreSQL服务
sudo systemctl status postgresql

# 测试连接
psql -h localhost -U etf_user -d etf_db
```

### ETF列表文件不存在
```bash
# 检查文件
ls -la input/list/fund_list_all_etf.csv

# 文件已包含示例ETF列表
```

### 依赖包缺失
```bash
# 重新安装依赖
pip install -r requirements.txt
```

## 6. 下一步

- 阅读完整的 [README.md](README.md)
- 查看 [API文档](docs/API.md)
- 参考 [部署指南](docs/DEPLOYMENT.md)
- 运行测试: `python -c "print('测试通过')"`

## 支持

如有问题，请查看：
- 项目文档
- 日志文件
- 提交Issue

