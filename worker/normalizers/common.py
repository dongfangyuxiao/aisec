"""
适配器注册表

定义所有可用的扫描引擎适配器
"""

ADAPTERS = {
    # 原有适配器
    "promptfoo": "worker.adapters.promptfoo:PromptfooAdapter",
    "gitleaks": "worker.adapters.gitleaks:GitleaksAdapter",
    "trivy": "worker.adapters.trivy:TrivyAdapter",
    "garak": "worker.adapters.garak:GarakAdapter",
    "semgrep": "worker.adapters.semgrep:SemgrepAdapter",
    "art": "worker.adapters.art:ARTAdapter",
    "agentdojo": "worker.adapters.agentdojo:AgentDojoAdapter",
    "giskard": "worker.adapters.giskard:GiskardAdapter",
    "presidio": "worker.adapters.presidio:PresidioAdapter",
    "deepfakebench": "worker.adapters.deepfakebench:DeepfakeBenchAdapter",
    "aasist": "worker.adapters.aasist:AASISTAdapter",
    "vlmevalkit": "worker.adapters.vlmevalkit:VLMEvalKitAdapter",
    
    # AI-Infra-Guard 适配器
    "ai_infra_scanner": "worker.adapters.ai_infra_guard:AIInfraScannerAdapter",
    "mcp_scanner": "worker.adapters.ai_infra_guard:MCPScannerAdapter",
    "agent_scanner": "worker.adapters.ai_infra_guard:AgentScannerAdapter",
    "prompt_security": "worker.adapters.ai_infra_guard:PromptSecurityAdapter",
    "claw_scan": "worker.adapters.ai_infra_guard:ClawScanAdapter",
}

# AI-Infra-Guard 扫描能力说明
AI_INFRA_GUARD_CAPABILITIES = {
    "ai_infra_scanner": {
        "name": "AI Infra 漏洞扫描",
        "description": "识别 57+ AI 框架组件的 CVE 漏洞",
        "risk_category": "ai_infra_vulnerability",
        "supported_asset_types": ["llm_endpoint", "api"],
    },
    "mcp_scanner": {
        "name": "MCP Server 扫描",
        "description": "检测 14 类 MCP Server 和 Agent Skills 安全风险",
        "risk_category": "mcp_security",
        "supported_asset_types": ["repo", "llm_endpoint"],
        "scan_modes": ["static", "dynamic"],
    },
    "agent_scanner": {
        "name": "Agent 安全扫描",
        "description": "多 Agent 自动化安全评估，支持 Dify、Coze 等平台",
        "risk_category": "agent_security",
        "supported_asset_types": ["repo", "agent"],
        "supported_platforms": ["dify", "coze", "langchain", "crewai"],
    },
    "prompt_security": {
        "name": "Prompt Security",
        "description": "越狱评估和提示词安全测试",
        "risk_category": "prompt_security",
        "supported_asset_types": ["llm_endpoint"],
        "attack_techniques": [
            "CaesarCipher", "Leetspeak", "Base64", "Stego", 
            "StrataSword", "AcrosticPoem"
        ],
    },
    "claw_scan": {
        "name": "ClawScan",
        "description": "OpenClaw 安全扫描，检测 Skill 风险和隐私泄露",
        "risk_category": "claw_security",
        "supported_asset_types": ["skill", "repo"],
    },
}
