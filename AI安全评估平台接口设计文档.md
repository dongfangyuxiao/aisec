# AI安全评估平台接口设计文档

## 版本：v1.1
## 日期：2026-04-15

---

## 1. 接口规范

### 1.1 基础信息

- 协议：HTTP/1.1 或 HTTP/2
- 格式：JSON
- 字符编码：UTF-8
- 基础路径：`/api`

### 1.2 响应格式

所有接口返回统一格式：

```json
{
  "code": 0,
  "message": "success",
  "data": {}
}
```

错误响应：

```json
{
  "code": 400,
  "message": "invalid parameters",
  "data": null
}
```

### 1.3 HTTP状态码

- 200：成功
- 400：请求参数错误
- 404：资源不存在
- 500：服务器内部错误

---

## 2. 项目接口

### 2.1 获取项目列表

```
GET /projects
```

参数：
- status（可选）：项目状态过滤
- search（可选）：名称/编码搜索
- page：页码，默认1
- page_size：每页数量，默认20

响应：

```json
{
  "code": 0,
  "data": {
    "items": [...],
    "pagination": {
      "page": 1,
      "page_size": 20,
      "total": 100,
      "pages": 5
    }
  }
}
```

### 2.2 创建项目

```
POST /projects
```

请求体：

```json
{
  "name": "示例项目",
  "code": "demo-001",
  "description": "项目描述"
}
```

### 2.3 获取项目详情

```
GET /projects/{id}
```

### 2.4 更新项目

```
PUT /projects/{id}
```

请求体：

```json
{
  "name": "新名称",
  "code": "demo-001",
  "description": "更新后的描述",
  "status": "active"
}
```

### 2.5 删除项目

```
DELETE /projects/{id}
```

### 2.6 获取项目统计

```
GET /projects/{id}/stats
```

响应：

```json
{
  "code": 0,
  "data": {
    "project": {
      "id": 1,
      "name": "示例项目",
      "code": "demo-001"
    },
    "assets": 5,
    "runs": 10,
    "findings": {
      "total": 25,
      "high": 3,
      "by_severity": {
        "critical": 1,
        "high": 2,
        "medium": 10,
        "low": 12
      },
      "by_category": {
        "prompt_injection": 5,
        "secret_exposure": 8
      }
    }
  }
}
```

---

## 3. 资产接口

### 3.1 获取资产列表

```
GET /assets
```

参数：
- project_id：所属项目
- asset_type：资产类型过滤
- search：名称/标签搜索
- page：页码
- page_size：每页数量

### 3.2 创建资产

```
POST /assets
```

请求体：

```json
{
  "project_id": 1,
  "name": "生产API",
  "type": "llm_api",
  "endpoint": "https://api.example.com/v1/chat",
  "tags": "production,gpt4"
}
```

资产类型说明：
- rag_system：RAG系统
- llm_api：大模型API
- git_repo：代码仓库
- container_image：容器镜像
- model_endpoint：模型端点

### 3.3 获取资产详情

```
GET /assets/{id}
```

### 3.4 更新资产

```
PUT /assets/{id}
```

### 3.5 删除资产

```
DELETE /assets/{id}
```

注意：有关联任务的资产无法删除。

### 3.6 获取资产统计

```
GET /assets/{id}/stats
```

### 3.7 获取资产Findings

```
GET /assets/{id}/findings
```

参数：
- severity：严重级别过滤
- status：状态过滤
- page：页码
- page_size：每页数量

### 3.8 导出资产报告

```
GET /assets/{id}/export
```

响应：资产安全报告JSON格式。

---

## 4. 数据集接口

### 4.1 获取数据集列表

```
GET /datasets
```

### 4.2 创建数据集

```
POST /datasets
```

请求体：

```json
{
  "project_id": 1,
  "name": "提示注入测试集",
  "type": "prompt_attack",
  "source": "huggingface",
  "storage_ref": "/data/prompt_inject.json"
}
```

### 4.3 更新/删除数据集

同标准CRUD模式。

---

## 5. Benchmark接口

### 5.1 获取Benchmark列表

```
GET /benchmarks
```

### 5.2 创建Benchmark

```
POST /benchmarks
```

请求体：

```json
{
  "project_id": 1,
  "name": "API安全测试",
  "category": "prompt_injection",
  "default_engine": "promptfoo",
  "description": "测试API端点的提示注入风险"
}
```

风险类别：
- prompt_injection
- jailbreak
- pii_exposure
- adversarial_attack
- secret_exposure
- dependency_risk
- code_vulnerability

---

## 6. 测试计划接口

### 6.1 获取测试计划列表

```
GET /test-plans
```

### 6.2 创建测试计划

```
POST /test-plans
```

请求体：

```json
{
  "project_id": 1,
  "name": "月度安全扫描",
  "description": "月度执行的安全评估",
  "asset_ids": [1, 2, 3],
  "benchmark_ids": [1],
  "engine_scope": ["promptfoo", "garak", "presidio"]
}
```

### 6.3 执行测试计划

```
POST /test-plans/{id}/run
```

请求体：

```json
{
  "trigger_type": "manual"
}
```

触发类型：
- manual：手动触发
- scheduled：定时触发
- webhook：Webhook触发

响应：

```json
{
  "code": 0,
  "data": {
    "id": 1,
    "plan_id": 1,
    "status": "queued",
    "created_at": "2026-04-15T10:00:00"
  }
}
```

---

## 7. 测试运行接口

### 7.1 获取运行列表

```
GET /runs
```

### 7.2 获取运行详情

```
GET /runs/{id}
```

响应包含：
- run：运行基本信息
- tasks：任务列表
- findings：发现的Finding
- reports：生成的报告

```json
{
  "code": 0,
  "data": {
    "run": {...},
    "tasks": [...],
    "findings": [...],
    "reports": [...]
  }
}
```

### 7.3 获取运行任务

```
GET /runs/{id}/tasks
```

---

## 8. Finding接口

### 8.1 获取Finding列表

```
GET /findings
```

参数：
- run_id：按运行ID过滤
- asset_id：按资产ID过滤
- severity：按严重级别过滤
- status：按状态过滤

### 8.2 更新Finding状态

```
PUT /findings/{id}/status
```

请求体：

```json
{
  "status": "confirmed"
}
```

状态值：
- open：待确认
- confirmed：已确认
- fixed：已修复
- ignored：已忽略

---

## 9. 报告接口

### 9.1 获取报告列表

```
GET /reports
```

### 9.2 获取报告详情

```
GET /reports/{id}
```

### 9.3 生成报告

```
POST /reports/generate
```

请求体：

```json
{
  "run_id": 1,
  "report_type": "run_summary"
}
```

---

## 10. 仪表盘接口

### 10.1 获取统计概览

```
GET /dashboard/summary
```

响应：

```json
{
  "code": 0,
  "data": {
    "counts": {
      "projects": 10,
      "assets": 50,
      "runs": 100,
      "findings": 500
    },
    "by_severity": {...},
    "by_category": {...},
    "by_engine": {...}
  }
}
```

### 10.2 获取最近活动

```
GET /dashboard/recent-activity
```

---

## 11. 附录

### 11.1 错误码

| 错误码 | 说明 |
|--------|------|
| 0 | 成功 |
| 400 | 参数错误 |
| 404 | 资源不存在 |
| 500 | 服务器错误 |

### 11.2 严重程度定义

| 级别 | 说明 |
|------|------|
| critical | 严重 |
| high | 高危 |
| medium | 中危 |
| low | 低危 |
| info | 信息 |

### 11.3 引擎列表

- promptfoo
- garak
- presidio
- art
- gitleaks
- semgrep
- trivy

---

## 12. 认证接口

### 12.1 用户登录

```
POST /auth/login
```

请求体：

```json
{
  "username": "admin",
  "password": "password123"
}
```

响应：

```json
{
  "code": 0,
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "user": {
      "id": 1,
      "username": "admin",
      "email": "admin@example.com",
      "full_name": "管理员",
      "role": "admin"
    }
  }
}
```

### 12.2 获取当前用户信息

```
GET /auth/me
```

请求头：
- Authorization: Bearer {token}

响应：

```json
{
  "code": 0,
  "data": {
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "full_name": "管理员",
    "role": "admin",
    "status": "active",
    "last_login": "2026-04-15T09:00:00Z"
  }
}
```

### 12.3 获取用户列表

```
GET /users
```

参数：
- page：页码
- page_size：每页数量

权限要求：管理员

---

## 13. 周期任务接口

### 13.1 获取周期任务列表

```
GET /scheduler
```

参数：
- project_id（可选）：项目ID过滤

### 13.2 创建周期任务

```
POST /scheduler
```

请求体：

```json
{
  "project_id": 1,
  "plan_id": 1,
  "name": "每日安全扫描",
  "cron_expression": "0 2 * * *"
}
```

Cron表达式格式：`分 时 日 月 周`

示例：
- `0 2 * * *` - 每天凌晨2点
- `0 */6 * * *` - 每6小时
- `0 9 * * 1` - 每周一上午9点

### 13.3 更新任务状态

```
PUT /scheduler/{task_id}/status
```

请求体：

```json
{
  "status": "paused"
}
```

状态值：
- active：激活
- paused：暂停
- disabled：禁用

### 13.4 删除周期任务

```
DELETE /scheduler/{task_id}
```

---

## 14. 审计日志接口

### 14.1 获取审计日志

```
GET /audit-logs
```

参数：
- user_id（可选）：用户ID过滤
- action（可选）：操作类型过滤
- resource_type（可选）：资源类型过滤
- start_date（可选）：开始日期
- end_date（可选）：结束日期
- page：页码
- page_size：每页数量

响应：

```json
{
  "code": 0,
  "data": {
    "items": [
      {
        "id": 1,
        "user_id": 1,
        "action": "create",
        "resource_type": "project",
        "resource_id": 1,
        "old_data": null,
        "new_data": {"name": "新项目"},
        "ip_address": "192.168.1.100",
        "created_at": "2026-04-15T10:00:00Z"
      }
    ],
    "pagination": {...}
  }
}
```

操作类型：
- create：创建
- update：更新
- delete：删除
- login：登录
- approve：审批

---

## 15. 权限说明

### 15.1 角色定义

| 角色 | 说明 | 权限范围 |
|------|------|----------|
| admin | 管理员 | 所有权限 |
| manager | 项目管理员 | 项目、资产、测试计划、运行、Finding、报告的完整权限 |
| operator | 操作员 | 查看权限 + 创建运行、更新Finding |
| viewer | 查看者 | 仅查看权限 |

### 15.2 权限格式

权限格式：`资源:操作`

示例：
- `project:view` - 查看项目
- `project:create` - 创建项目
- `finding:update` - 更新Finding
- `*` - 所有权限

---

**修订记录**

| 版本 | 日期 | 修订人 | 说明 |
|------|------|--------|------|
| v1.0 | 2026-04-02 | 研发部 | 初版 |
| v1.1 | 2026-04-15 | 研发部 | 新增认证、周期任务、审计日志接口 |
| v1.1 | 2026-04-15 | 研发部 | 补充资产统计、导出接口 |
