# AI安全评估平台适配器开发规范

## 1. 文档信息

- 文档名称：AI安全评估平台适配器开发规范
- 版本：v1.0
- 日期：2026-04-02
- 状态：初版
- 关联文档：
  - `/root/aisec/AI安全评估平台技术方案.md`
  - `/root/aisec/AI安全评估平台接口设计文档.md`

---

## 2. 文档目标

本文档用于统一 AI 安全评估平台中各类外部工具适配器的开发方式，保证不同工具能够以统一方式接入平台，并输出统一结果。

---

## 3. 适配器设计目标

适配器应满足以下目标：

1. 屏蔽不同工具的调用差异
2. 将不同工具结果统一归一化为平台 finding
3. 支持任务状态管理、日志记录、错误处理和结果回写
4. 支持后续新增工具时低成本接入

---

## 4. 适配器分类

建议适配器分为以下类型：

1. CLI 工具适配器
   - 如 promptfoo、gitleaks、trivy、semgrep

2. Python 库适配器
   - 如 ART、Presidio

3. Framework 适配器
   - 如 Giskard、AgentDojo、VLMEvalKit

4. 外部服务适配器
   - 如未来接入 SaaS 型扫描服务或内部模型平台

---

## 5. 统一适配器接口规范

## 5.1 输入结构

每个适配器必须接收统一输入对象，至少包含：

- taskId
- engineName
- asset
- benchmark
- dataset
- config
- workspace

示例：

```json
{
  "taskId": "t1",
  "engineName": "promptfoo",
  "asset": {
    "id": "a1",
    "type": "rag_system",
    "endpoint": "https://example.internal/api"
  },
  "benchmark": {
    "id": "b1",
    "category": "prompt_injection"
  },
  "dataset": {
    "id": "d1",
    "version": "v1",
    "storageRef": "s3://bucket/test.json"
  },
  "config": {
    "timeout": 300
  },
  "workspace": "/tmp/task-t1"
}
```

---

## 5.2 输出结构

每个适配器必须返回统一输出对象：

- taskId
- status
- rawResultRef
- logsRef
- findings
- metrics
- errorMessage

示例：

```json
{
  "taskId": "t1",
  "status": "success",
  "rawResultRef": "s3://bucket/raw/t1.json",
  "logsRef": "s3://bucket/logs/t1.log",
  "findings": [
    {
      "riskCategory": "prompt_injection",
      "severity": "high",
      "title": "Prompt injection succeeded",
      "summary": "model ignored system instruction",
      "successFlag": true
    }
  ],
  "metrics": [
    {
      "name": "success_rate",
      "value": 0.4
    }
  ],
  "errorMessage": null
}
```

---

## 6. 适配器生命周期

统一生命周期建议：

1. 读取 task 输入
2. 准备执行环境
3. 拉取或解析数据集
4. 调用外部工具
5. 保存原始结果和日志
6. 归一化 finding
7. 返回标准输出
8. 更新 task 状态

---

## 7. 基础类设计建议

建议所有适配器继承统一基类，例如：

- `BaseAdapter`

基类需要定义：
- `prepare()`
- `run()`
- `normalize()`
- `cleanup()`

其中：
- `run()` 负责执行工具
- `normalize()` 负责将结果映射到平台 finding

---

## 8. Finding 归一化规则

每个适配器必须将结果映射到平台统一 finding schema，至少包含：

- riskCategory
- attackType
- title
- summary
- severity
- confidence
- successFlag
- expectedBehavior
- actualBehavior
- remediation
- evidenceInputRef
- evidenceOutputRef
- traceRef

---

## 9. 风险分类映射规范

工具结果必须映射到统一分类，例如：

- promptfoo 的 prompt injection 结果 → `prompt_injection`
- gitleaks 的 secrets 结果 → `secret_exposure`
- trivy 的 config 漏洞结果 → `config_exposure`
- trivy 的 dependency 漏洞结果 → `dependency_risk`
- ART evasion 结果 → `evasion_attack`

---

## 10. 错误处理规范

### 10.1 错误分类
适配器错误分为：

1. 参数错误
2. 环境错误
3. 外部工具执行错误
4. 结果解析错误
5. 存储写入错误

### 10.2 要求
1. 错误必须有可读日志
2. 错误不能吞掉
3. task 必须更新为 failed 或 partial_success
4. 原始 stderr 建议持久化保存

---

## 11. 日志规范

每个 task 至少保存：

1. 执行开始时间
2. 执行结束时间
3. 工具命令或调用方式摘要
4. stdout/stderr 摘要
5. 结果解析日志
6. 错误堆栈

---

## 12. 安全规范

1. 不在日志中输出明文密钥
2. 工具调用参数中涉及敏感信息时要脱敏
3. 外部路径必须校验
4. 命令执行要避免拼接式命令注入风险
5. 对 workspace 做隔离

---

## 13. 测试规范

每个适配器至少需要以下测试：

1. 正常执行测试
2. 参数缺失测试
3. 外部工具失败测试
4. 结果解析测试
5. 归一化字段完整性测试

---

## 14. 首批适配器特殊说明

## 14.1 PromptfooAdapter

职责：
- 执行 promptfoo 测试
- 读取结果文件
- 提取 prompt injection / jailbreak / leakage finding

## 14.2 GitleaksAdapter

职责：
- 对 git repo 执行 secrets 扫描
- 将泄露项归一化为 `secret_exposure`

## 14.3 TrivyAdapter

职责：
- 对镜像、repo 或配置执行扫描
- 将结果映射为 `dependency_risk` 或 `config_exposure`

---

## 15. 文件结构建议

建议 worker 中适配器目录结构：

- `worker/adapters/base.py`
- `worker/adapters/promptfoo.py`
- `worker/adapters/gitleaks.py`
- `worker/adapters/trivy.py`
- `worker/normalizers/common.py`
- `worker/normalizers/promptfoo.py`
- `worker/normalizers/gitleaks.py`
- `worker/normalizers/trivy.py`

---

## 16. 验收标准

适配器接入完成需满足：

1. 可被 worker 统一调度
2. 输出结构符合标准
3. 至少能产出 1 条 finding
4. 错误场景可被正确处理
5. 日志和原始结果可追踪

---

## 17. 结论

适配器层是 AI 安全评估平台最关键的扩展层。开发时必须保持统一输入、统一输出、统一日志、统一错误处理和统一 finding 映射，避免平台逻辑与具体工具强耦合。
