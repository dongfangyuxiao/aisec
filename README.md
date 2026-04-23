# AI Security Evaluation Platform

企业级AI系统安全评估平台，整合主流安全工具，提供统一的评估流程和结果管理。

## 核心特性

- **多引擎整合** - 集成12个安全评估引擎，覆盖提示注入、越狱攻击、敏感信息泄露、对抗样本等多种风险场景
- **统一工作流** - 标准化的项目-资产-测试计划-执行-结果管理流程
- **专项评估** - 支持Agent行为追踪、RAG质量评估、多模态安全检测
- **权限管理** - 基于角色的访问控制（RBAC），支持四级权限体系
- **自动化调度** - 支持周期性任务执行和报告订阅

## 快速开始

### 环境要求

- Python 3.9+
- Node.js 16+
- SQLite 3 或 PostgreSQL

### 安装

```bash
# 后端
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 前端
cd frontend
npm install
```

### 启动服务

```bash
# 后端服务 (端口 8001)
cd backend
source .venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8001

# Worker
cd worker
python -m main

# 前端 (端口 5173)
cd frontend
npm run dev
```

访问 http://localhost:5173 开始使用。

## 使用说明

基本流程：

1. 创建项目并添加待评估的资产
2. 配置测试计划，选择评估引擎
3. 执行测试，Worker 自动调度任务
4. 查看评估结果和生成报告

## 项目结构

```
aisec/
├── backend/          # FastAPI 后端服务
├── frontend/         # React 前端界面
├── worker/           # 评估任务执行器
└── docs/             # 项目文档
```

## 技术栈

- 后端: FastAPI + SQLAlchemy + Pydantic
- 前端: React + TypeScript + Ant Design
- 数据库: SQLite / PostgreSQL
- 认证: JWT

## 文档

详细文档请参考项目根目录下的 markdown 文件。

## License

MIT
