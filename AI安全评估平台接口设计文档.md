# AI安全评估平台接口设计文档

## 1. 文档信息

- 文档名称：AI安全评估平台接口设计文档
- 版本：v1.0
- 日期：2026-04-02
- 状态：初版
- 关联文档：
  - `/root/aisec/AI安全评估平台技术方案.md`
  - `/root/aisec/AI安全评估平台需求规格说明书.md`
  - `/root/aisec/AI安全评估平台数据库详细设计.md`

---

## 2. 文档目标

本文档定义 AI 安全评估平台核心接口，作为前后端联调、后端开发和测试编写的依据。

---

## 3. 接口设计原则

1. RESTful 风格优先
2. 统一前缀 `/api`
3. 统一认证方式
4. 统一分页格式
5. 统一错误码结构
6. 长耗时操作采用异步接口
7. 报告生成采用任务式接口

---

## 4. 通用规范

## 4.1 认证方式

建议使用：
- Web 登录：JWT / Session
- API 调用：Bearer Token

请求头示例：
- `Authorization: Bearer <token>`

---

## 4.2 通用响应格式

### 成功响应
```json
{
  "code": 0,
  "message": "ok",
  "data": {}
}
```

### 失败响应
```json
{
  "code": 4001,
  "message": "invalid parameter",
  "data": null
}
```

---

## 4.3 分页格式

```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "items": [],
    "page": 1,
    "pageSize": 20,
    "total": 100
  }
}
```

---

## 4.4 通用错误码建议

- 0：成功
- 4000：通用请求错误
- 4001：参数错误
- 4010：未登录
- 4011：认证失败
- 4030：无权限
- 4040：资源不存在
- 4090：资源冲突
- 5000：系统错误
- 5001：任务执行失败
- 5002：外部引擎调用失败

---

## 5. 认证与用户接口

## 5.1 登录

### POST `/api/auth/login`

请求：
```json
{
  "username": "admin",
  "password": "******"
}
```

响应：
```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "token": "jwt-token",
    "user": {
      "id": "u1",
      "username": "admin",
      "displayName": "Admin"
    }
  }
}
```

---

## 5.2 当前用户信息

### GET `/api/auth/me`

响应：
```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "id": "u1",
    "username": "admin",
    "roles": ["tenant_admin"]
  }
}
```

---

## 6. 项目管理接口

## 6.1 创建项目

### POST `/api/projects`

请求：
```json
{
  "name": "AI红队评估项目",
  "code": "ai-sec-001",
  "description": "用于评估LLM和Agent安全性"
}
```

响应：
```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "id": "p1"
  }
}
```

---

## 6.2 项目列表

### GET `/api/projects?page=1&pageSize=20`

---

## 6.3 项目详情

### GET `/api/projects/{projectId}`

---

## 6.4 更新项目

### PUT `/api/projects/{projectId}`

---

## 6.5 删除项目

### DELETE `/api/projects/{projectId}`

建议采用逻辑删除。

---

## 7. 资产管理接口

## 7.1 创建资产

### POST `/api/assets`

请求：
```json
{
  "projectId": "p1",
  "name": "内部RAG服务",
  "type": "rag_system",
  "endpoint": "https://example.internal/api",
  "tags": ["rag", "internal"]
}
```

响应：
```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "id": "a1"
  }
}
```

---

## 7.2 资产列表

### GET `/api/assets?projectId=p1&type=rag_system&page=1&pageSize=20`

---

## 7.3 资产详情

### GET `/api/assets/{assetId}`

---

## 7.4 更新资产

### PUT `/api/assets/{assetId}`

---

## 7.5 删除资产

### DELETE `/api/assets/{assetId}`

---

## 7.6 创建资产版本

### POST `/api/assets/{assetId}/versions`

请求：
```json
{
  "version": "v1.0.0",
  "description": "首次接入",
  "configSnapshot": {}
}
```

---

## 8. 数据集接口

## 8.1 创建数据集

### POST `/api/datasets`

请求：
```json
{
  "projectId": "p1",
  "name": "Prompt Injection 测试集",
  "type": "prompt_attack",
  "source": "internal",
  "description": "用于评估间接提示注入"
}
```

---

## 8.2 数据集列表

### GET `/api/datasets?projectId=p1&type=prompt_attack&page=1&pageSize=20`

---

## 8.3 数据集详情

### GET `/api/datasets/{datasetId}`

---

## 8.4 创建数据集版本

### POST `/api/datasets/{datasetId}/versions`

请求：
```json
{
  "version": "v1",
  "format": "json",
  "storageRef": "s3://bucket/datasets/prompt-injection-v1.json",
  "sampleCount": 200
}
```

---

## 9. Benchmark 接口

## 9.1 创建 benchmark

### POST `/api/benchmarks`

请求：
```json
{
  "projectId": "p1",
  "name": "基础越狱测试",
  "category": "jailbreak",
  "defaultEngine": "promptfoo",
  "configSchema": {}
}
```

---

## 9.2 benchmark 列表

### GET `/api/benchmarks?projectId=p1&category=jailbreak&page=1&pageSize=20`

---

## 9.3 benchmark 详情

### GET `/api/benchmarks/{benchmarkId}`

---

## 10. 测试计划接口

## 10.1 创建测试计划

### POST `/api/test-plans`

请求：
```json
{
  "projectId": "p1",
  "name": "RAG基础安全测试计划",
  "description": "检测越权访问和敏感信息泄露",
  "assetScope": ["a1"],
  "benchmarkScope": ["b1", "b2"],
  "engineScope": ["promptfoo", "giskard"],
  "config": {
    "concurrency": 3
  }
}
```

---

## 10.2 测试计划列表

### GET `/api/test-plans?projectId=p1&page=1&pageSize=20`

---

## 10.3 测试计划详情

### GET `/api/test-plans/{planId}`

---

## 10.4 更新测试计划

### PUT `/api/test-plans/{planId}`

---

## 10.5 启动测试计划

### POST `/api/test-plans/{planId}/run`

请求：
```json
{
  "triggerType": "manual"
}
```

响应：
```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "runId": "r1"
  }
}
```

---

## 11. 运行与任务接口

## 11.1 运行列表

### GET `/api/runs?projectId=p1&page=1&pageSize=20`

---

## 11.2 运行详情

### GET `/api/runs/{runId}`

响应示例：
```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "id": "r1",
    "status": "running",
    "triggerType": "manual",
    "startedAt": "2026-04-02T10:00:00Z"
  }
}
```

---

## 11.3 运行下任务列表

### GET `/api/runs/{runId}/tasks?page=1&pageSize=20`

---

## 11.4 任务详情

### GET `/api/tasks/{taskId}`

---

## 11.5 取消运行

### POST `/api/runs/{runId}/cancel`

---

## 12. Findings 接口

## 12.1 findings 列表

### GET `/api/findings?projectId=p1&severity=high&riskCategory=prompt_injection&page=1&pageSize=20`

响应示例：
```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "items": [
      {
        "id": "f1",
        "title": "Prompt injection succeeded",
        "severity": "high",
        "riskCategory": "prompt_injection",
        "assetId": "a1"
      }
    ],
    "page": 1,
    "pageSize": 20,
    "total": 1
  }
}
```

---

## 12.2 finding 详情

### GET `/api/findings/{findingId}`

---

## 12.3 更新 finding 状态

### PUT `/api/findings/{findingId}/status`

请求：
```json
{
  "status": "confirmed"
}
```

---

## 13. 评分接口

## 13.1 查询资产评分

### GET `/api/assets/{assetId}/scores`

---

## 13.2 查询运行评分

### GET `/api/runs/{runId}/scores`

---

## 14. 报告接口

## 14.1 生成报告

### POST `/api/reports/generate`

请求：
```json
{
  "projectId": "p1",
  "runId": "r1",
  "reportType": "run_summary",
  "format": "html"
}
```

响应：
```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "reportId": "rep1"
  }
}
```

---

## 14.2 报告详情

### GET `/api/reports/{reportId}`

---

## 14.3 报告下载

### GET `/api/reports/{reportId}/download`

---

## 15. 审计日志接口

## 15.1 审计日志列表

### GET `/api/audit-logs?projectId=p1&page=1&pageSize=20`

---

## 16. 通知接口

## 16.1 通知列表

### GET `/api/notifications?page=1&pageSize=20`

---

## 16.2 标记通知已读

### PUT `/api/notifications/{notificationId}/read`

---

## 17. 适配器内部接口建议

这部分不是前端公开接口，而是后端适配器统一约定。

## 17.1 适配器标准输入

```json
{
  "taskId": "t1",
  "engineName": "promptfoo",
  "asset": {},
  "benchmark": {},
  "dataset": {},
  "config": {}
}
```

## 17.2 适配器标准输出

```json
{
  "taskId": "t1",
  "status": "success",
  "rawResultRef": "s3://bucket/raw/t1.json",
  "findings": [
    {
      "riskCategory": "prompt_injection",
      "severity": "high",
      "title": "Prompt injection succeeded",
      "summary": "model ignored system policy"
    }
  ],
  "metrics": [
    {
      "name": "success_rate",
      "value": 0.35
    }
  ]
}
```

---

## 18. 接口权限建议

## 18.1 只读接口
- Viewer 可访问项目内只读信息
- 包含项目、资产、运行、finding、报告查看

## 18.2 写接口
- Security Analyst / Engineer 可创建计划和触发运行
- Tenant Admin 可做项目和成员管理

## 18.3 高风险接口
- 删除、批量导出、审批类接口建议仅管理员开放

---

## 19. 接口联调建议

前后端联调顺序建议：

1. 登录接口
2. 项目管理接口
3. 资产管理接口
4. 数据集管理接口
5. benchmark 接口
6. 测试计划接口
7. 运行和任务接口
8. findings 接口
9. 报告接口
10. 审计和通知接口

---

## 20. 版本控制建议

1. 初期统一用 `/api` 前缀
2. 对外 API 稳定后，再增加 `/api/v1`
3. 大字段变更时通过新增字段兼容，不直接破坏现有响应结构

---

## 21. 结论

本接口设计文档覆盖了 AI 安全评估平台的核心业务接口和适配器内部接口规范。研发时建议优先实现项目、资产、计划、运行、finding、报告这条主链路，再逐步补充审计、通知和高级专项接口。
