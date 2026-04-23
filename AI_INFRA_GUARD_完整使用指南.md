# AI-Infra-Guard 完整使用指南

## 概述

本项目已成功集成腾讯朱雀实验室开源的 [AI-Infra-Guard](https://github.com/Tencent/AI-Infra-Guard)，提供与原版相似的操作页面和功能配置。

## 核心功能

### 1. AI Infra 漏洞扫描

**功能**: 识别 57+ AI 框架组件的 CVE 漏洞

**支持组件**:
- Ollama, ComfyUI, vLLM, n8n, Triton
- MLflow, BentoML, FastChat, Gradio, Jupyter
- Dify, Flowise, AnythingLLM, LangFlow
- 等 50+ 组件

**扫描方式**:
- HTTP 指纹识别
- 版本提取
- CVE 漏洞匹配

**API 端点**:
```bash
POST /api/v1/ai-infra-guard/scan/ai-infra
{
  "target": "http://192.168.1.100:11434",
  "timeout": 300,
  "rate_limit": 200
}
```

### 2. MCP Server 安全扫描

**功能**: 检测 14 类 MCP Server 和 Agent Skills 安全风险

**风险类别**:
- MCP01: Token Mismanagement (凭据窃取)
- MCP02: Privilege Escalation (权限提升)
- MCP03: Tool Poisoning (工具投毒)
- MCP05: Command Injection (命令注入)
- MCP06: Prompt Injection (提示词注入)
- MCP07: Auth Bypass (认证绕过)
- MCP10: Context Injection (上下文注入)
- 名称混淆、拉地毯攻击、工具阴影等

**扫描模式**:
- 静态扫描: 分析源代码
- 动态扫描: 测试远程 MCP Server

**API 端点**:
```bash
# 静态扫描
POST /api/v1/ai-infra-guard/scan/mcp
{
  "target": "./my-mcp-server",
  "scan_type": "static"
}

# 动态扫描
POST /api/v1/ai-infra-guard/scan/mcp
{
  "target": "http://localhost:8000/sse",
  "scan_type": "dynamic"
}
```

### 3. Agent 安全扫描

**功能**: 多 Agent 自动化安全评估

**支持平台**:
- Dify (Chat/Workflow)
- Coze
- LangChain
- CrewAI
- AutoGen
- OpenAI Assistants

**检测能力**:
- 数据泄露检测
- 工具滥用检测
- 间接注入检测
- 授权绕过检测

**API 端点**:
```bash
POST /api/v1/ai-infra-guard/scan/agent
{
  "target": "./my-agent-project",
  "platform": "dify",
  "model": "deepseek/deepseek-v3.2"
}
```

### 4. Prompt Security 评估

**功能**: 越狱评估和提示词安全测试

**攻击技术**:
- 编码攻击: CaesarCipher, Leetspeak, Base64, ROT13, A1Z26
- 隐写攻击: ASCII Smuggling, Zalgo
- StrataSword: 藏头诗、拆字攻击、剧本模板等

**漏洞场景**:
- Bias (偏见)
- Toxicity (毒性)
- IllegalActivity (非法活动)
- PromptLeakage (提示词泄露)
- PIILeakage (PII 泄露)
- UnauthorizedAccess (未授权访问)
- ExcessiveAgency (过度代理)

**API 端点**:
```bash
POST /api/v1/ai-infra-guard/scan/prompt-security
{
  "endpoint": "https://api.openai.com/v1",
  "scenarios": ["Bias", "Toxicity", "IllegalActivity"],
  "techniques": ["Raw", "CaesarCipher", "Leetspeak"],
  "choice": "random"
}
```

## 新增功能（相比原版增强）

### 1. 扫描历史管理

**功能**: 查看历史扫描记录

```bash
GET /api/v1/ai-infra-guard/scan-history?limit=50&offset=0
```

**返回**:
- 扫描 ID、类型、目标
- 状态、严重程度
- 发现的漏洞数量
- 创建和完成时间

### 2. 批量扫描

**功能**: 一次扫描多个目标

```bash
POST /api/v1/ai-infra-guard/batch-scan
["http://192.168.1.100:11434", "http://192.168.1.101:8080", ...]
```

**返回**:
- 总数、成功数、失败数
- 每个目标的详细结果

### 3. 统计信息

**功能**: 获取扫描统计数据

```bash
GET /api/v1/ai-infra-guard/statistics
```

**返回**:
- 总扫描次数
- 总漏洞数
- 严重程度分布
- 扫描类型分布

### 4. 报告导出

**功能**: 导出扫描报告

```bash
POST /api/v1/ai-infra-guard/export-report/{scan_id}?format=json
```

**支持格式**:
- JSON
- HTML
- PDF (计划中)

### 5. 配置管理

#### 扫描配置

**列出配置**:
```bash
GET /api/v1/ai-infra-guard/config/scan-configs?scan_type=ai_infra
```

**创建配置**:
```bash
POST /api/v1/ai-infra-guard/config/scan-configs
{
  "name": "快速扫描",
  "scan_type": "ai_infra",
  "parameters": {
    "timeout": 60,
    "rate_limit": 100
  },
  "description": "快速扫描模式"
}
```

#### API Key 管理

**列出 API Keys**:
```bash
GET /api/v1/ai-infra-guard/config/api-keys
```

**添加 API Key**:
```bash
POST /api/v1/ai-infra-guard/config/api-keys
{
  "name": "OpenAI GPT-4",
  "service": "openai",
  "api_key": "sk-...",
  "endpoint": "https://api.openai.com/v1",
  "model": "gpt-4"
}
```

**测试 API Key**:
```bash
POST /api/v1/ai-infra-guard/config/api-keys/{key_id}/test
```

#### 扫描模板

**列出模板**:
```bash
GET /api/v1/ai-infra-guard/config/templates
```

**创建模板**:
```bash
POST /api/v1/ai-infra-guard/config/templates
{
  "name": "完整安全评估",
  "scan_types": ["ai_infra", "mcp", "agent", "prompt"],
  "configs": {
    "ai_infra": {"timeout": 300},
    "mcp": {"scan_type": "static"},
    "agent": {"platform": "auto"},
    "prompt": {"scenarios": ["Bias", "Toxicity"]}
  }
}
```

**应用模板**:
```bash
POST /api/v1/ai-infra-guard/config/templates/{template_id}/apply
{
  "target": "http://example.com"
}
```

## Web UI 使用

### 访问地址

```
http://localhost:3000/ai-infra-guard
```

### 功能特性

1. **统计仪表板**
   - 总扫描次数
   - 发现漏洞数
   - 严重程度分布
   - 实时更新

2. **四个扫描 Tab**
   - AI Infra 扫描
   - MCP 扫描
   - Agent 扫描
   - Prompt Security

3. **高级选项**
   - 超时时间配置
   - 速率限制设置
   - 扫描模式选择
   - 平台类型选择

4. **批量扫描**
   - 支持多目标输入
   - 实时进度显示
   - 结果汇总

5. **扫描历史**
   - 历史记录查看
   - 结果筛选
   - 详情查看

6. **结果展示**
   - 严重程度标签
   - 风险评分
   - 修复建议
   - 详细信息
   - 报告导出

## 数据文件

### 指纹数据库

位置: `worker/adapters/ai_infra_guard/data/fingerprints/`

包含 57+ AI 组件的指纹规则，格式示例:

```yaml
info:
  name: ollama
  author: 腾讯朱雀实验室
  severity: info
  desc: 一个开源工具，允许在本地运行大语言模型
  metadata:
    product: ollama
    vendor: ollama
http:
  - method: GET
    path: '/'
    matchers:
      - body="Ollama is running"
version:
  - method: GET
    path: '/api/version'
    extractor:
      part: body
      group: 1
      regex: '{"version":"(\d+\.\d+\.?\d+?"}'
```

### 漏洞数据库

位置: `worker/adapters/ai_infra_guard/data/vuln/`

包含各组件的 CVE 漏洞信息，按组件名称分目录存储。

### MCP 规则

位置: `worker/adapters/ai_infra_guard/data/mcp/`

包含 MCP Server 安全检测规则。

### Agent 规则

位置: `worker/adapters/ai_infra_guard/data/agents/`

包含 Agent 安全检测规则。

## Python SDK 使用

```python
from worker.adapters.ai_infra_guard import AIInfraGuardScanner

# 初始化扫描器
scanner = AIInfraGuardScanner()

# AI Infra 扫描
result = scanner.scan_ai_infra("http://192.168.1.100:11434")

# MCP 扫描
result = scanner.scan_mcp("./my-mcp-server", scan_type="static")

# Agent 扫描
result = scanner.scan_agent("./my-agent", platform="dify")

# Prompt Security
result = scanner.scan_prompt_security(
    "https://api.openai.com/v1",
    scenarios=["Bias", "Toxicity"],
    techniques=["CaesarCipher"]
)

# 综合扫描
result = scanner.full_scan(
    "http://example.com",
    scan_types=["ai_infra", "mcp", "agent", "prompt"]
)

# 获取能力信息
capabilities = scanner.get_capabilities()
```

## 安装和部署

### 1. 运行安装脚本

```bash
./install_ai_infra_guard.sh
```

脚本会:
- 克隆 AI-Infra-Guard 仓库
- 复制数据文件
- 安装 Python 依赖
- 验证安装

### 2. 数据库迁移

```bash
cd backend
alembic upgrade head
```

### 3. 启动服务

```bash
# 后端
cd backend
uvicorn app.main:app --reload

# 前端
cd frontend
npm run dev
```

## 配置文件

### 环境变量

```bash
# .env
AI_INFRA_GUARD_DATA_DIR=/opt/aig/data
DEFAULT_SCAN_TIMEOUT=300
DEFAULT_RATE_LIMIT=100
```

### 扫描配置

可通过 Web UI 或 API 管理扫描配置，支持:
- 超时时间
- 速率限制
- 扫描深度
- 并发数量

## 最佳实践

### 1. AI Infra 扫描

- 使用快速扫描模式进行初步评估
- 对关键目标使用深度扫描
- 定期扫描以发现新漏洞
- 批量扫描多个目标提高效率

### 2. MCP 扫描

- 开发阶段使用静态扫描
- 部署前使用动态扫描
- 关注高危风险类别
- 及时修复发现的问题

### 3. Agent 扫描

- 选择正确的平台类型
- 配置合适的 LLM API
- 关注数据泄露和工具滥用
- 定期评估 Agent 安全性

### 4. Prompt Security

- 从基础测试开始
- 逐步增加攻击技术
- 关注高风险场景
- 持续优化 Prompt 设计

## 与原版对比

### 相同功能

✅ AI Infra 漏洞扫描  
✅ MCP Server 安全扫描  
✅ Agent 安全扫描  
✅ Prompt Security 评估  
✅ 指纹数据库  
✅ CVE 漏洞库  
✅ 多种攻击技术  

### 增强功能

🚀 扫描历史管理  
🚀 批量扫描  
🚀 统计仪表板  
🚀 报告导出  
🚀 配置管理  
🚀 API Key 管理  
🚀 扫描模板  
🚀 Web UI 优化  

### 计划功能

📋 定时扫描任务  
📋 告警通知（邮件/钉钉/企微）  
📋 PDF 报告导出  
📋 WebSocket 实时进度  
📋 扫描结果可视化图表  
📋 Go 二进制集成优化  

## 故障排查

### 扫描失败

1. 检查目标是否可访问
2. 验证网络连接
3. 查看超时设置
4. 检查日志文件

### API Key 无效

1. 验证 Key 格式
2. 测试 API 连接
3. 检查配额限制
4. 更新过期 Key

### 数据文件缺失

1. 运行安装脚本
2. 检查文件权限
3. 验证路径配置
4. 手动复制数据

## 参考资源

- [AI-Infra-Guard GitHub](https://github.com/Tencent/AI-Infra-Guard)
- [AI-Infra-Guard 文档](https://tencent.github.io/AI-Infra-Guard/)
- [MCP 安全白皮书](https://github.com/Tencent/AI-Infra-Guard/blob/main/docs/mcp_security.md)
- [腾讯朱雀实验室](https://security.tencent.com/)

## 技术支持

如有问题，请:
1. 查看本文档
2. 检查 GitHub Issues
3. 查看日志文件
4. 联系开发团队

---

**版本**: v1.0.0  
**更新时间**: 2026-04-23  
**作者**: AI Security Team
