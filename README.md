# AI安全评估平台

这是一个从零搭建的 AI 安全评估平台 MVP，当前包含：

- 后端 API（FastAPI）
- Worker 执行器骨架
- 前端管理台骨架（React + Vite）
- 文档与基础启动配置

## 目录

- `backend/` 后端服务
- `worker/` 异步执行器与适配器
- `frontend/` 管理台
- `infra/` 预留运维目录
- `*.md` 方案与设计文档

## 本地启动

### 后端
```bash
cd /root/aisec/backend
pip install -e .
uvicorn app.main:app --reload --host 0.0.0.0 --port 8002
```

### Worker
```bash
cd /root/aisec
pip install -e ./backend -e ./worker
python -m worker.main
```

### 前端
```bash
cd /root/aisec/frontend
cp .env.example .env
npm install
npm run dev -- --host 0.0.0.0
```

### Docker Compose
```bash
docker compose up
```

## 当前状态

当前实现为 MVP 骨架：
- 支持基础实体管理
- 支持创建测试计划并启动 run
- 支持 worker 消费 task 并生成模拟 finding
- 支持前端查看基础列表页

后续将继续补充：
- 更多 CRUD 接口
- 真实工具适配器接入
- 报告生成与详情展示
- 完整鉴权与 RBAC
