# ETF数据采集系统 - 项目结构

## 核心文件

### 主程序
- `main.py` - 主程序入口，支持多种采集模式

### 配置文件
- `config/config.yaml` - 主配置文件
- `env.example` - 环境变量模板

### 核心模块

#### 数据采集 (`collectors/`)
- `base.py` - 基础采集器抽象类
- `etf_collector.py` - ETF数据采集器
- `data_fetcher.py` - 数据获取器（akshare接口）
- `repository.py` - 数据访问层

#### 数据库 (`database/`)
- `connection.py` - 数据库连接管理
- `models.py` - 数据模型定义
- `migrations/` - 数据库迁移文件

#### 工具模块 (`utils/`)
- `config_manager.py` - 配置管理
- `logger.py` - 日志配置
- `monitoring.py` - 监控告警
- `progress_manager.py` - 进度管理
- `validators.py` - 数据验证

#### 脚本工具 (`scripts/`)
- `generate_report.py` - 生成采集报告

### 工具文件
- `akshare_patch.py` - akshare网络补丁

### 文档
- `README.md` - 项目说明文档
- `QUICKSTART.md` - 快速开始指南
- `PROJECT_SUMMARY.md` - 项目总结
- `docs/` - 详细文档目录

### 数据目录
- `input/list/` - ETF列表文件
- `output/` - 输出数据目录
- `logs/` - 日志文件目录

### 测试
- `tests/` - 单元测试目录（已清空）

## 已删除的文件

为了保持项目简洁，以下文件已被删除：

### 调试和测试文件
- `test_akshare_fix.py` - akshare修复测试
- `test_connection.py` - 连接测试
- `test_etf_collector_fix.py` - 采集器修复测试
- `test_price_fix.py` - 价格数据修复测试
- `test_problematic_etf.py` - 问题ETF测试
- `test_simple.py` - 简单测试
- `test_simplified_fetcher.py` - 简化获取器测试
- `test_simplified_sina.py` - 简化新浪接口测试
- `test_sina_fix.py` - 新浪接口修复测试
- `quick_test.py` - 快速测试
- `fix_akshare_bug.py` - akshare bug修复
- `fix_database.py` - 数据库修复
- `fix_logs.py` - 日志修复
- `get_cookies_advanced.py` - 高级cookies获取
- `get_real_cookies.py` - 真实cookies获取

### 文档文件
- `BROWSER_COOKIES_GUIDE.md` - 浏览器cookies指南
- `COOKIES_EXPLANATION.md` - cookies说明
- `DATA_FETCHER_OPTIMIZATION_SUMMARY.md` - 数据获取器优化总结
- `SINA_INTERFACE_FIX_SUMMARY.md` - 新浪接口修复总结
- `CLEANUP_SUMMARY.md` - 清理总结
- `BULK_PROCESSING_OPTIMIZATION.md` - 大量数据处理优化
- `BATCH_PROCESSING_GUIDE.md` - 批处理指南

### 配置文件
- `config/config.dev.yaml` - 开发环境配置
- `config/config.prod.yaml` - 生产环境配置

## 使用建议

### 日常使用
1. 使用 `main.py` 进行数据采集
2. 使用 `akshare_patch.py` 进行网络修复
3. 使用 `scripts/generate_report.py` 生成报告

### 开发调试
1. 查看 `logs/` 目录下的日志文件
2. 使用 `scripts/` 目录下的脚本工具
3. 参考 `docs/` 目录下的详细文档

### 生产部署
1. 使用 `config/config.yaml` 配置
2. 设置定时任务运行 `main.py`
3. 监控 `logs/` 目录下的日志文件

## 项目特点

- ✅ **简洁明了**: 删除冗余文件，保持核心功能
- ✅ **易于维护**: 清晰的目录结构，便于理解和维护
- ✅ **功能完整**: 保留所有核心功能，去除调试文件
- ✅ **文档齐全**: 保留必要的文档，删除重复内容
- ✅ **工具完备**: 保留必要的工具，删除临时文件
