# AI-Infra-Guard 集成说明

本项目已将腾讯朱雀实验室开源的 [AI-Infra-Guard](https://github.com/Tencent/AI-Infra-Guard) 集成到 aisec 安全评估平台中。

## 集成能力

### 1. AI Infra 漏洞扫描 (`ai_infra_scanner`)

- **功能**: 识别 57+ AI 框架组件的 CVE 漏洞
- **支持组件**: Ollama, ComfyUI, vLLM, n8n, Triton, MLflow, BentoML, FastChat, Gradio, Jupyter, Dify, Flowise, AnythingLLM 等
- **扫描方式**: HTTP 指纹识别 + CVE 数据库匹配
- **风险类别**: `ai_infra_vulnerability`

### 2. MCP Server 扫描 (`mcp_scanner`)

- **功能**: 检测 14 类 MCP Server 和 Agent Skills 安全风险
- **支持模式**: 
  - 静态扫描: 分析源代码
  - 动态扫描: 测试远程 MCP Server
- **覆盖风险**:
  - MCP01: Token 管理不当
  - MCP02: 权限提升
  - MCP03: 工具投毒
  - MCP05: 命令注入
  - MCP06: 提示词注入
  - MCP07: 认证绕过
  - MCP10: 上下文注入
  - 名称混淆、拉地毯攻击等

### 3. Agent 安全扫描 (`agent_scanner`)

- **功能**: 多 Agent 自动化安全评估
- **支持平台**: Dify, Coze, LangChain, CrewAI, AutoGen
- **检测能力**:
  - 数据泄露检测
  - 工具滥用检测
  - 间接注入检测
  - 授权绕过检测

### 4. Prompt Security (`prompt_security`)

- **功能**: 越狱评估和提示词安全测试
- **攻击技术**:
  - 编码攻击: CaesarCipher, Leetspeak, Base64, ROT13, A1Z26
  - 隐写攻击: ASCII Smuggling, Zalgo
  - StrataSword: 藏头诗、拆字攻击、剧本模板等
- **漏洞场景**: Bias, Toxicity, IllegalActivity, PromptLeakage, PIILeakage 等

## API 端点

### 获取能力信息
```bash
GET /api/v1/ai-infra-guard/capabilities
```

### AI Infra 扫描
```bash
POST /api/v1/ai-infra-guard/scan/ai-infra
{
  "target": "http://192.168.1.100:11434",
  "timeout": 300,
  "rate_limit": 200
}
```

### MCP 扫描
```bash
POST /api/v1/ai-infra-guard/scan/mcp
{
  "target": "./my-mcp-server",
  "scan_type": "static"  // 或 "dynamic"
}
```

### Agent 扫描
```bash
POST /api/v1/ai-infra-guard/scan/agent
{
  "target": "./my-agent-project",
  "platform": "dify"  // 或 "coze", "langchain", "auto"
}
```

### Prompt Security
```bash
POST /api/v1/ai-infra-guard/scan/prompt-security
{
  "endpoint": "https://api.openai.com/v1",
  "scenarios": ["Bias", "Toxicity", "IllegalActivity"],
  "techniques": ["Raw", "CaesarCipher", "Leetspeak"],
  "choice": "random"
}
```

### 综合扫描
```bash
POST /api/v1/ai-infra-guard/scan/combined
{
  "target": "http://example.com",
  "scan_types": ["ai_infra", "mcp", "agent", "prompt"]
}
```

## 前端页面

访问 `/ai-infra-guard` 路径可使用 Web UI 进行扫描:

1. **AI Infra 扫描**: 输入目标 URL/IP 进行组件漏洞扫描
2. **MCP 扫描**: 选择静态/动态模式扫描 MCP Server
3. **Agent 扫描**: 指定平台类型扫描 Agent
4. **Prompt Security**: 配置攻击方法和场景进行越狱测试

## 安装

```bash
# 运行安装脚本
./install_ai_infra_guard.sh
```

安装脚本会:
1. 克隆 AI-Infra-Guard 仓库到 `/opt/aig/`
2. 复制指纹和漏洞数据库到适配器目录
3. 安装所需的 Python 依赖
4. 验证安装结果

## 目录结构

```
aisec/
├── worker/
│   └── adapters/
│       └── ai_infra_guard/
│           ├── __init__.py           # 导出所有适配器
│           ├── ai_infra_scanner.py   # AI Infra 扫描
│           ├── mcp_scanner.py        # MCP 扫描
│           ├── agent_scanner.py      # Agent 扫描
│           ├── prompt_security.py    # Prompt Security
│           ├── claw_scanner.py       # ClawScan
│           ├── scanner_wrapper.py    # 统一包装器
│           └── data/
│               ├── fingerprints/     # 指纹数据库
│               └── vuln/              # 漏洞数据库
├── backend/
│   └── app/
│       ├── api/
│       │   └── routes/
│       │       └── ai_infra_guard.py # API 路由
│       └── models/
│           └── entities.py          # 扩展的数据库模型
└── frontend/
    └── src/
        └── components/
            └── ai-infra-guard/
                └── AIInfraGuardPage.tsx # 前端页面
```

## 数据库模型

扩展了以下数据表:

- `ai_infra_scans`: AI Infra Guard 扫描记录
- `ai_infra_vulnerabilities`: 发现的漏洞详情
- `mcp_risks`: MCP Server 安全风险
- `agent_findings`: Agent 安全扫描发现
- `prompt_security_tests`: Prompt Security 测试结果
- `ai_infra_components`: AI 组件指纹库

## 依赖

- Python 3.8+
- PyYAML
- aiohttp (MCP Scan)
- pydantic (Agent Scan)
- openai (Prompt Security)

## 注意事项

1. **LLM API**: Agent 扫描和 Prompt Security 需要配置 LLM API Key
2. **Go 编译**: 如果需要编译 AI-Infra-Guard 原生二进制，需要安装 Go
3. **网络访问**: 动态扫描需要网络访问目标端点

## 许可证

AI-Infra-Guard 遵循 Apache 2.0 许可证

## 参考

- [AI-Infra-Guard GitHub](https://github.com/Tencent/AI-Infra-Guard)
- [AI-Infra-Guard 文档](https://tencent.github.io/AI-Infra-Guard/)
