# AI安全评估平台

一套面向企业AI系统的安全评估工具集，支持多类型风险评估与统一报告输出。

## 功能概览

### 安全评估能力
- **提示注入与越狱攻击** - Promptfoo、Garak
- **敏感信息泄露** - Gitleaks、Presidio  
- **依赖与配置风险** - Trivy
- **对抗样本攻击** - ART
- **代码安全漏洞** - Semgrep
- **Agent安全评估** - AgentDojo
- **RAG质量评估** - Giskard
- **多模态安全** - DeepfakeBench、AASIST、VLMEvalKit

### 平台能力
- **权限管理** - 四级角色权限（admin/manager/operator/viewer）
- **用户认证** - JWT Token认证
- **审计日志** - 完整的操作记录
- **周期任务** - Cron定时执行测试计划
- **报告订阅** - 自动生成和发送报告

## 快速启动

### 环境准备

```bash
# 安装依赖
cd backend
pip install -e .

cd ../worker
pip install -e .

cd ../frontend
npm install
```

### 启动服务

```bash
# 1. 启动后端 (端口8002)
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8002

# 2. 启动Worker
cd worker
python -m main

# 3. 启动前端 (端口5173)
cd frontend
npm run dev -- --host 0.0.0.0
```

或使用 Docker Compose：

```bash
docker compose up -d
```

## 使用流程

1. **创建项目** - 在管理台创建评估项目
2. **添加资产** - 配置待评估的AI系统（API端点、代码仓库、镜像等）
3. **配置测试计划** - 选择要执行的安全评估引擎
4. **执行测试** - Worker自动调度并执行评估任务
5. **查看结果** - 统一查看Findings和生成报告

## 项目结构

```
.
├── backend/          # FastAPI后端服务
├── frontend/         # React管理界面
├── worker/           # 评估任务执行器
├── infra/            # 部署配置
└── *.md              # 设计文档
```

## 技术栈

- 后端：Python + FastAPI + SQLAlchemy
- 前端：React + Ant Design + Vite
- 数据库：SQLite（开发）/ PostgreSQL（生产）

## 开发文档

- 需求规格：AI安全评估平台需求规格说明书.md
- 技术方案：AI安全评估平台技术方案.md
- 数据库设计：AI安全评估平台数据库详细设计.md
- 接口设计：AI安全评估平台接口设计文档.md

## License

MIT
