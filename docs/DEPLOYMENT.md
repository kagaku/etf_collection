# 部署指南

## 部署环境要求

### 系统要求
- Linux (Ubuntu 18.04+, CentOS 7+) 或 Windows 10+
- Python 3.8+
- PostgreSQL 12+
- 内存: 最少 2GB，推荐 4GB+
- 磁盘: 最少 10GB 可用空间

### 网络要求
- 能够访问互联网（用于数据获取）
- 能够访问邮件服务器（用于告警）

## 部署步骤

### 1. 系统准备

#### Ubuntu/Debian
```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装Python和pip
sudo apt install python3 python3-pip python3-venv -y

# 安装PostgreSQL
sudo apt install postgresql postgresql-contrib -y

# 安装其他依赖
sudo apt install git curl wget -y
```

#### CentOS/RHEL
```bash
# 更新系统
sudo yum update -y

# 安装EPEL仓库
sudo yum install epel-release -y

# 安装Python和pip
sudo yum install python3 python3-pip -y

# 安装PostgreSQL
sudo yum install postgresql postgresql-server postgresql-contrib -y

# 初始化PostgreSQL
sudo postgresql-setup initdb
sudo systemctl enable postgresql
sudo systemctl start postgresql
```

### 2. 数据库配置

```bash
# 切换到postgres用户
sudo -u postgres psql

# 创建数据库和用户
CREATE DATABASE etf_db;
CREATE USER etf_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE etf_db TO etf_user;
ALTER USER etf_user CREATEDB;

# 退出
\q
```

### 3. 应用部署

```bash
# 创建应用目录
sudo mkdir -p /opt/etf-collection-system
sudo chown $USER:$USER /opt/etf-collection-system

# 克隆代码
cd /opt/etf-collection-system
git clone <repository-url> .

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 4. 配置文件

```bash
# 复制配置文件
cp config/config.yaml config/config.prod.yaml
cp env.example .env

# 编辑生产配置
nano config/config.prod.yaml
nano .env
```

生产配置示例：
```yaml
database:
  host: localhost
  port: 5432
  database: etf_db
  username: etf_user
  password: ${DB_PASSWORD}

collector:
  etf_list_path: input/list/fund_list_all_etf.csv
  batch_size: 50
  request_delay: 1.0
  max_retries: 3
  enable_concurrent: false
  max_workers: 2

monitoring:
  enable_alerts: true
  enable_email: true
  smtp_host: smtp.gmail.com
  smtp_port: 587
  alert_thresholds:
    max_failure_rate: 0.15
    max_duration_minutes: 60
```

环境变量配置：
```bash
# 数据库配置
DB_HOST=localhost
DB_PORT=5432
DB_NAME=etf_db
DB_USER=etf_user
DB_PASSWORD=your_secure_password

# 告警配置
ALERT_EMAIL_ENABLED=true
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password
RECEIVER_EMAILS=admin@example.com,dev@example.com

# 日志配置
LOG_LEVEL=INFO
LOG_DIR=/opt/etf-collection-system/logs
```

### 5. 初始化数据库

```bash
# 激活虚拟环境
source venv/bin/activate

# 初始化数据库表
python -c "
from database.connection import init_database
from utils.config_manager import AppConfig

config = AppConfig.from_yaml('config/config.prod.yaml')
db_manager = init_database(config.database.__dict__)
db_manager.create_tables()
print('数据库表创建成功')
"
```

### 6. 准备ETF列表

```bash
# 确保ETF列表文件存在
ls -la input/list/fund_list_all_etf.csv

# 如果不存在，创建示例文件
mkdir -p input/list
cat > input/list/fund_list_all_etf.csv << EOF
code,name,market
510300,沪深300ETF,上海
159919,沪深300ETF,深圳
510500,中证500ETF,上海
159915,创业板ETF,深圳
510050,上证50ETF,上海
EOF
```

### 7. 测试运行

```bash
# 测试日常采集
python main.py --mode daily --days 3 --config config/config.prod.yaml

# 检查日志
tail -f logs/etf_collector.log
```

## Docker部署

### 1. 创建Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建非root用户
RUN useradd -m -u 1000 etfuser && chown -R etfuser:etfuser /app
USER etfuser

# 设置环境变量
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# 默认命令
CMD ["python", "main.py", "--mode", "daily", "--days", "7"]
```

### 2. 创建docker-compose.yml

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:13
    environment:
      POSTGRES_DB: etf_db
      POSTGRES_USER: etf_user
      POSTGRES_PASSWORD: your_secure_password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    restart: unless-stopped

  etf-collector:
    build: .
    environment:
      DB_HOST: postgres
      DB_PORT: 5432
      DB_NAME: etf_db
      DB_USER: etf_user
      DB_PASSWORD: your_secure_password
    volumes:
      - ./logs:/app/logs
      - ./output:/app/output
      - ./config:/app/config
    depends_on:
      - postgres
    restart: unless-stopped

volumes:
  postgres_data:
```

### 3. 部署命令

```bash
# 构建和启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f etf-collector

# 停止服务
docker-compose down
```

## 定时任务配置

### 1. Linux Crontab

```bash
# 编辑crontab
crontab -e

# 添加定时任务
# 每个工作日18:00执行日常采集
0 18 * * 1-5 cd /opt/etf-collection-system && source venv/bin/activate && python main.py --mode daily --days 7 >> /var/log/etf_collector.log 2>&1

# 每周日凌晨2:00执行全量检查
0 2 * * 0 cd /opt/etf-collection-system && source venv/bin/activate && python main.py --mode full --days 30 >> /var/log/etf_weekly.log 2>&1

# 每天凌晨1:00生成报告
0 1 * * * cd /opt/etf-collection-system && source venv/bin/activate && python scripts/generate_report.py >> /var/log/etf_report.log 2>&1
```

### 2. Systemd服务

创建服务文件 `/etc/systemd/system/etf-collector.service`：

```ini
[Unit]
Description=ETF Data Collection System
After=network.target postgresql.service

[Service]
Type=oneshot
User=etfuser
Group=etfuser
WorkingDirectory=/opt/etf-collection-system
Environment=PATH=/opt/etf-collection-system/venv/bin
ExecStart=/opt/etf-collection-system/venv/bin/python main.py --mode daily --days 7 --config config/config.prod.yaml
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

创建定时器文件 `/etc/systemd/system/etf-collector.timer`：

```ini
[Unit]
Description=Run ETF Collector Daily
Requires=etf-collector.service

[Timer]
OnCalendar=Mon-Fri 18:00
Persistent=true

[Install]
WantedBy=timers.target
```

启用服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable etf-collector.timer
sudo systemctl start etf-collector.timer
```

## 监控和维护

### 1. 日志监控

```bash
# 实时查看日志
tail -f logs/etf_collector.log

# 查看错误日志
tail -f logs/error.log

# 日志轮转配置
sudo nano /etc/logrotate.d/etf-collector
```

日志轮转配置：
```
/opt/etf-collection-system/logs/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 etfuser etfuser
    postrotate
        systemctl reload etf-collector
    endscript
}
```

### 2. 系统监控

```bash
# 检查服务状态
systemctl status etf-collector.timer

# 检查数据库连接
psql -h localhost -U etf_user -d etf_db -c "SELECT 1;"

# 检查磁盘空间
df -h /opt/etf-collection-system

# 检查内存使用
free -h
```

### 3. 备份策略

```bash
# 数据库备份脚本
#!/bin/bash
BACKUP_DIR="/opt/backups/etf-collection-system"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# 备份数据库
pg_dump -h localhost -U etf_user etf_db > $BACKUP_DIR/etf_db_$DATE.sql

# 备份配置文件
cp -r /opt/etf-collection-system/config $BACKUP_DIR/config_$DATE

# 清理旧备份（保留30天）
find $BACKUP_DIR -name "*.sql" -mtime +30 -delete
find $BACKUP_DIR -name "config_*" -mtime +30 -exec rm -rf {} \;
```

### 4. 性能优化

```bash
# PostgreSQL性能调优
sudo nano /etc/postgresql/13/main/postgresql.conf

# 调整关键参数
shared_buffers = 256MB
effective_cache_size = 1GB
work_mem = 4MB
maintenance_work_mem = 64MB
```

## 故障排查

### 1. 常见问题

#### 数据库连接失败
```bash
# 检查PostgreSQL服务
sudo systemctl status postgresql

# 检查连接配置
psql -h localhost -U etf_user -d etf_db

# 检查防火墙
sudo ufw status
```

#### 权限问题
```bash
# 检查文件权限
ls -la /opt/etf-collection-system/

# 修复权限
sudo chown -R etfuser:etfuser /opt/etf-collection-system/
sudo chmod -R 755 /opt/etf-collection-system/
```

#### 内存不足
```bash
# 检查内存使用
free -h

# 添加交换空间
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### 2. 日志分析

```bash
# 分析错误日志
grep "ERROR" logs/etf_collector.log | tail -20

# 分析性能问题
grep "duration_seconds" logs/etf_collector.log | awk '{print $NF}' | sort -n

# 统计成功率
grep "success_rate" logs/etf_collector.log | tail -10
```

## 安全考虑

### 1. 网络安全
- 使用防火墙限制数据库访问
- 配置SSL/TLS加密
- 定期更新系统和依赖包

### 2. 数据安全
- 定期备份数据库
- 加密敏感配置信息
- 限制数据库用户权限

### 3. 访问控制
- 使用非root用户运行应用
- 配置适当的文件权限
- 监控系统访问日志

## 扩展部署

### 1. 高可用部署
- 使用PostgreSQL主从复制
- 配置负载均衡
- 实现故障转移

### 2. 分布式部署
- 使用消息队列
- 实现任务分发
- 配置集群管理

### 3. 云部署
- 使用云数据库服务
- 配置自动扩缩容
- 实现监控告警

