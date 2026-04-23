"""
AI-Infra-Guard 集成模块

提供以下扫描能力：
1. AI Infra 漏洞扫描 - 识别 57+ AI 框架组件的 CVE 漏洞
2. MCP Server 扫描 - 检测 14 类安全风险
3. Agent 扫描 - 多 Agent 自动化安全评估
4. Prompt Security - 越狱评估和提示词安全测试
"""

from .ai_infra_scanner import AIInfraScannerAdapter
from .mcp_scanner import MCPScannerAdapter
from .agent_scanner import AgentScannerAdapter
from .prompt_security import PromptSecurityAdapter

__all__ = [
    'AIInfraScannerAdapter',
    'MCPScannerAdapter',
    'AgentScannerAdapter',
    'PromptSecurityAdapter',
]
