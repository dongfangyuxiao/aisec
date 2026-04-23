# GitHub提交指南

## 本地提交步骤

### 1. 配置Git（首次使用）
```bash
git config user.email "your-email@example.com"
git config user.name "Your Name"
```

### 2. 添加所有更改
```bash
cd /root/aisec
git add -A
```

### 3. 提交更改
```bash
git commit -m "AI安全评估平台 v1.4 完整发布

- 新增12个安全评估引擎
- Agent/RAG专项评估能力
- 多模态安全检测（深伪/语音）
- RBAC权限系统
- 审计日志
- 周期任务调度
- 报告订阅
- 审批工作流
- 完整前端界面"
```

### 4. 推送到GitHub
```bash
# 如果有远程仓库
git push origin main

# 如果没有远程仓库，先添加
git remote add origin https://github.com/yourusername/aisec.git
git push -u origin main
```

## 快速测试步骤

### 1. 克隆并安装依赖
```bash
# 克隆仓库
git clone https://github.com/yourusername/aisec.git
cd aisec

# 安装后端依赖
pip install -e ./backend

# 安装Worker依赖
pip install -e ./worker

# 安装前端依赖
cd frontend
npm install
cd ..
```

### 2. 初始化数据库
```bash
cd backend
python -c "from app.core.database import Base, engine; from app.models.entities import *; Base.metadata.create_all(bind=engine)"
python scripts/init_data.py
cd ..
```

### 3. 启动服务

**终端1 - 启动后端：**
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8002
```

**终端2 - 启动Worker：**
```bash
cd worker
AISEC_WORKER_LOOP=1 python -m main
```

**终端3 - 启动前端：**
```bash
cd frontend
npm run dev -- --host 0.0.0.0
```

### 4. 访问测试

- 打开浏览器访问：http://localhost:5173
- 先访问后端API文档：http://localhost:8002/docs

### 5. 创建测试用户

在API文档中执行：
```bash
# 或者直接访问
POST http://localhost:8002/api/auth/login
{
  "username": "admin",
  "password": "admin123"
}
```

注意：首次使用需要先在数据库中创建用户记录。

## Docker部署（可选）

```bash
# 使用Docker Compose一键启动
docker compose up -d

# 查看日志
docker compose logs -f
```

## 访问地址

| 服务 | 地址 |
|------|------|
| 前端 | http://localhost:5173 |
| 后端API | http://localhost:8002 |
| API文档 | http://localhost:8002/docs |

## 测试账号

如需创建测试用户，请在后端执行：
```python
from app.core.database import SessionLocal
from app.core.auth import get_password_hash
from app.models.entities import User
from datetime import UTC, datetime

db = SessionLocal()
user = User(
    username="admin",
    email="admin@example.com",
    password_hash=get_password_hash("admin123"),
    full_name="管理员",
    role="admin",
    status="active",
    created_at=datetime.now(UTC)
)
db.add(user)
db.commit()
print("用户创建成功")
```
