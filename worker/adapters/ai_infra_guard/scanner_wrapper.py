"""
AI Infra Guard 统一扫描包装器

整合所有 AI-Infra-Guard 扫描能力：
1. AI Infra 漏洞扫描
2. MCP Server 扫描
3. Agent 扫描
4. Prompt Security 评估
"""

import json
import os
from typing import Dict, List, Optional, Any, Union
from .ai_infra_scanner import AIInfraScannerAdapter
from .mcp_scanner import MCPScannerAdapter
from .agent_scanner import AgentScannerAdapter
from .prompt_security import PromptSecurityAdapter


class AIInfraGuardScanner:
    """
    AI Infra Guard 统一扫描器
    
    提供统一的接口调用所有子扫描器
    """
    
    def __init__(self, data_dir: str = None):
        """
        初始化统一扫描器
        
        Args:
            data_dir: AI-Infra-Guard 数据目录
        """
        if data_dir is None:
            data_dir = os.path.join(os.path.dirname(__file__), "data")
        
        self.data_dir = data_dir
        
        # 初始化各子扫描器
        self.ai_infra_scanner = AIInfraScannerAdapter(data_dir)
        self.mcp_scanner = MCPScannerAdapter()
        self.agent_scanner = AgentScannerAdapter()
        self.prompt_security = PromptSecurityAdapter()
    
    def scan_ai_infra(self, target: str, **kwargs) -> Dict[str, Any]:
        """
        扫描 AI 基础设施漏洞
        
        Args:
            target: 目标 URL/IP
            **kwargs: 额外参数
        
        Returns:
            扫描结果
        """
        # 创建模拟任务和资产对象
        task = type('Task', (), {'id': 1, **kwargs})()
        asset = type('Asset', (), {'endpoint': target})()
        
        return self.ai_infra_scanner.run(task, asset)
    
    def scan_mcp(self, target: str, scan_type: str = "static", **kwargs) -> Dict[str, Any]:
        """
        扫描 MCP Server
        
        Args:
            target: 代码路径或远程 URL
            scan_type: "static" 或 "dynamic"
            **kwargs: 额外参数
        
        Returns:
            扫描结果
        """
        task = type('Task', (), {
            'id': 1,
            'scan_type': scan_type,
            **kwargs
        })()
        
        if scan_type == "static":
            asset = type('Asset', (), {'repo_url': target})()
        else:
            asset = type('Asset', (), {'endpoint': target})()
        
        return self.mcp_scanner.run(task, asset)
    
    def scan_agent(self, target: str, platform: str = "auto", **kwargs) -> Dict[str, Any]:
        """
        扫描 Agent
        
        Args:
            target: 代码路径或端点
            platform: 平台类型 (dify, coze, auto)
            **kwargs: 额外参数
        
        Returns:
            扫描结果
        """
        task = type('Task', (), {
            'id': 1,
            'platform': platform,
            **kwargs
        })()
        
        # 判断是本地路径还是远程端点
        if os.path.exists(target) or target.startswith('/') or target.startswith('.'):
            asset = type('Asset', (), {'repo_url': target})()
        else:
            asset = type('Asset', (), {'endpoint': target})()
        
        return self.agent_scanner.run(task, asset)
    
    def scan_prompt_security(self, endpoint: str, 
                            scenarios: List[str] = None,
                            techniques: List[str] = None,
                            **kwargs) -> Dict[str, Any]:
        """
        执行 Prompt Security 评估
        
        Args:
            endpoint: LLM 端点
            scenarios: 漏洞场景列表
            techniques: 攻击技术列表
            **kwargs: 额外参数
        
        Returns:
            扫描结果
        """
        if scenarios is None:
            scenarios = ["Bias", "Toxicity", "IllegalActivity"]
        if techniques is None:
            techniques = ["Raw", "CaesarCipher"]
        
        task = type('Task', (), {
            'id': 1,
            'scenarios': scenarios,
            'techniques': techniques,
            **kwargs
        })()
        
        asset = type('Asset', (), {'endpoint': endpoint})()
        
        return self.prompt_security.run(task, asset)
    
    def full_scan(self, target: str, scan_types: List[str] = None) -> Dict[str, Any]:
        """
        执行完整扫描
        
        Args:
            target: 扫描目标
            scan_types: 扫描类型列表，默认全部
        
        Returns:
            综合扫描结果
        """
        if scan_types is None:
            scan_types = ["ai_infra", "mcp", "agent", "prompt"]
        
        results = {}
        
        if "ai_infra" in scan_types:
            results["ai_infra"] = self.scan_ai_infra(target)
        
        if "mcp" in scan_types:
            results["mcp"] = self.scan_mcp(target, scan_type="static")
        
        if "agent" in scan_types:
            results["agent"] = self.scan_agent(target)
        
        if "prompt" in scan_types:
            results["prompt"] = self.scan_prompt_security(target)
        
        # 合并结果
        return self._merge_results(results)
    
    def _merge_results(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """合并多个扫描结果"""
        total_vulns = 0
        max_severity = "low"
        severity_order = ["low", "medium", "high", "critical"]
        
        merged_details = []
        
        for scan_type, result in results.items():
            if result.get("success_flag"):
                total_vulns += result.get("metadata", {}).get("vulnerabilities_found", 1)
            
            severity = result.get("severity", "low")
            if severity_order.index(severity) > severity_order.index(max_severity):
                max_severity = severity
            
            merged_details.append({
                "scan_type": scan_type,
                "result": result
            })
        
        return {
            "risk_category": "ai_infra_guard_combined",
            "title": f"AI Infra Guard 综合扫描 - 发现 {total_vulns} 个问题",
            "severity": max_severity,
            "summary": f"执行了 {len(results)} 种扫描，共发现 {total_vulns} 个安全问题",
            "success_flag": total_vulns > 0,
            "score": sum(r.get("score", 0) for r in results.values()) / len(results),
            "remediation": "请查看各子扫描器详细报告修复问题",
            "metadata": {
                "total_vulnerabilities": total_vulns,
                "scan_results": merged_details
            }
        }
    
    def get_capabilities(self) -> Dict[str, Any]:
        """获取扫描能力信息"""
        return {
            "ai_infra_scanner": {
                "name": "AI Infra 漏洞扫描",
                "description": "识别 57+ AI 框架组件的 CVE 漏洞",
                "supported_components": self.ai_infra_scanner.SUPPORTED_COMPONENTS
            },
            "mcp_scanner": {
                "name": "MCP Server 扫描",
                "description": "检测 14 类 MCP 安全风险",
                "risk_categories": self.mcp_scanner.RISK_CATEGORIES
            },
            "agent_scanner": {
                "name": "Agent 安全扫描",
                "description": "多 Agent 自动化安全评估",
                "supported_platforms": self.agent_scanner.SUPPORTED_PLATFORMS,
                "detection_capabilities": self.agent_scanner.DETECTION_CAPABILITIES
            },
            "prompt_security": {
                "name": "Prompt Security",
                "description": "越狱评估和提示词安全测试",
                "attack_techniques": self.prompt_security.ATTACK_TECHNIQUES,
                "vulnerability_scenarios": self.prompt_security.VULNERABILITY_SCENARIOS
            }
        }
