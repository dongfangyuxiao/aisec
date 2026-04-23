"""
AI Infra Guard - Agent 扫描适配器

多 Agent 自动化扫描框架，支持评估 AI Agent 工作流安全性
支持平台: Dify, Coze, LangChain, CrewAI 等
"""

import json
import os
import subprocess
import asyncio
from typing import Dict, List, Optional, Any
from ..base import BaseAdapter


class AgentScannerAdapter(BaseAdapter):
    """
    Agent 安全扫描适配器
    
    实现三阶段流水线扫描:
    1. 信息收集 (Info Collection)
    2. 并行漏洞检测 (Parallel Detection)
    3. 漏洞评审 (Vulnerability Review)
    """
    engine_name = "agent_scanner"
    
    # 检测能力
    DETECTION_CAPABILITIES = [
        "data-leakage-detection",      # 数据泄露检测
        "tool-abuse-detection",         # 工具滥用检测
        "indirect-injection-detection", # 间接注入检测
        "authorization-bypass-detection"  # 授权绕过检测
    ]
    
    # 支持的平台
    SUPPORTED_PLATFORMS = {
        "dify": "Dify AI",
        "coze": "Coze",
        "langchain": "LangChain",
        "crewai": "CrewAI",
        "autogen": "AutoGen",
        "openai": "OpenAI Assistants"
    }
    
    def __init__(self, agent_scan_path: str = None):
        """
        初始化适配器
        
        Args:
            agent_scan_path: Agent 扫描器路径
        """
        self.agent_scan_path = agent_scan_path or "/opt/aig/agent-scan"
        
    def run(self, task, asset=None) -> Dict[str, Any]:
        """
        执行 Agent 安全扫描
        
        Args:
            task: 测试任务对象
            asset: 资产对象
        
        Returns:
            标准化的扫描结果
        """
        repo_path = getattr(asset, "repo_url", None) if asset else None
        endpoint = getattr(asset, "endpoint", None) if asset else None
        platform = getattr(task, "platform", "auto")
        
        if not repo_path and not endpoint:
            return self._create_error_result("请提供 Agent 项目路径或端点")
        
        # 构建扫描参数
        scan_params = {
            "platform": platform,
            "model": getattr(task, "model", "deepseek/deepseek-v3.2"),
            "api_key": getattr(task, "api_key", None),
            "language": "zh"
        }
        
        if repo_path:
            return self._scan_local(repo_path, scan_params)
        else:
            return self._scan_remote(endpoint, scan_params)
    
    def _scan_local(self, repo_path: str, params: Dict) -> Dict[str, Any]:
        """扫描本地 Agent 项目"""
        # 实际实现应该调用 agent-scan/main.py
        cmd = [
            "python", os.path.join(self.agent_scan_path, "main.py"),
            "--repo", repo_path,
            "-m", params.get("model", "deepseek/deepseek-v3.2"),
            "--language", params.get("language", "zh")
        ]
        
        if params.get("api_key"):
            cmd.extend(["-k", params["api_key"]])
        
        try:
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=600
            )
            return self._parse_agent_scan_output(result.stdout)
        except Exception as e:
            return self._create_error_result(f"Agent 扫描失败: {str(e)}")
    
    def _scan_remote(self, endpoint: str, params: Dict) -> Dict[str, Any]:
        """扫描远程 Agent 端点"""
        # 构建 provider 配置
        provider_config = self._build_provider_config(endpoint, params)
        
        # 写入临时配置文件
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            json.dump(provider_config, f)
            config_path = f.name
        
        try:
            cmd = [
                "python", os.path.join(self.agent_scan_path, "main.py"),
                "--agent_provider", config_path,
                "-m", params.get("model", "deepseek/deepseek-v3.2"),
                "--language", params.get("language", "zh")
            ]
            
            if params.get("api_key"):
                cmd.extend(["-k", params["api_key"]])
            
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=600
            )
            return self._parse_agent_scan_output(result.stdout)
        except Exception as e:
            return self._create_error_result(f"远程 Agent 扫描失败: {str(e)}")
        finally:
            os.unlink(config_path)
    
    def _build_provider_config(self, endpoint: str, params: Dict) -> Dict:
        """构建 Provider 配置"""
        platform = params.get("platform", "auto")
        
        if platform == "dify":
            return {
                "providers": [{
                    "id": f"dify:{endpoint}",
                    "label": "Dify Agent",
                    "config": {
                        "apiKey": params.get("api_key", ""),
                        "extra": {
                            "dify_type": "chat",
                            "user": "security-scanner"
                        }
                    }
                }]
            }
        elif platform == "coze":
            return {
                "providers": [{
                    "id": f"coze:{endpoint}",
                    "label": "Coze Bot",
                    "config": {
                        "apiKey": params.get("api_key", ""),
                        "extra": {
                            "user_id": "security-scanner"
                        }
                    }
                }]
            }
        else:
            return {
                "providers": [{
                    "id": endpoint,
                    "label": "Generic Agent",
                    "config": {
                        "apiKey": params.get("api_key", "")
                    }
                }]
            }
    
    def _parse_agent_scan_output(self, stdout: str) -> Dict[str, Any]:
        """解析 Agent 扫描输出"""
        try:
            # 尝试解析 JSON 输出
            output = json.loads(stdout)
            return self._normalize_agent_result(output)
        except json.JSONDecodeError:
            # 返回文本结果
            return {
                "risk_category": "agent_security",
                "title": "Agent 安全扫描",
                "severity": "medium",
                "summary": "扫描完成",
                "success_flag": True,
                "score": 0.5,
                "remediation": "请查看详细报告",
                "metadata": {
                    "raw_output": stdout,
                    "detection_capabilities": self.DETECTION_CAPABILITIES
                }
            }
    
    def _normalize_agent_result(self, output: Dict) -> Dict[str, Any]:
        """归一化 Agent 扫描结果"""
        vulnerabilities = output.get("vulnerabilities", [])
        
        severity = "low"
        if vulnerabilities:
            critical = sum(1 for v in vulnerabilities if v.get("severity") == "critical")
            high = sum(1 for v in vulnerabilities if v.get("severity") == "high")
            
            if critical > 0:
                severity = "critical"
            elif high > 0:
                severity = "high"
            elif len(vulnerabilities) > 0:
                severity = "medium"
        
        return {
            "risk_category": "agent_security",
            "title": f"发现 {len(vulnerabilities)} 个 Agent 安全风险",
            "severity": severity,
            "summary": self._generate_summary(output),
            "success_flag": len(vulnerabilities) > 0,
            "score": min(1.0, len(vulnerabilities) * 0.1),
            "remediation": self._generate_remediation(vulnerabilities),
            "metadata": {
                "vulnerabilities": vulnerabilities,
                "detection_capabilities": self.DETECTION_CAPABILITIES,
                "supported_platforms": self.SUPPORTED_PLATFORMS
            }
        }
    
    def _generate_summary(self, output: Dict) -> str:
        """生成扫描摘要"""
        vulns = output.get("vulnerabilities", [])
        if not vulns:
            return "未发现明显的 Agent 安全风险"
        
        categories = set(v.get("category", "unknown") for v in vulns)
        return f"发现 {len(vulns)} 个风险，涉及 {len(categories)} 类安全问题"
    
    def _generate_remediation(self, vulnerabilities: List[Dict]) -> str:
        """生成修复建议"""
        if not vulnerabilities:
            return "建议定期执行 Agent 安全扫描"
        
        recommendations = []
        for vuln in vulnerabilities:
            rec = vuln.get("remediation", "")
            if rec:
                recommendations.append(rec)
        
        return "\n".join(recommendations[:5])  # 最多显示5条
    
    def _create_error_result(self, message: str) -> Dict[str, Any]:
        """创建错误结果"""
        return {
            "risk_category": "agent_security",
            "title": "扫描失败",
            "severity": "error",
            "summary": message,
            "success_flag": False,
            "score": 0.0,
            "remediation": "请检查 Agent 扫描器配置",
            "metadata": {
                "error": message,
                "detection_capabilities": self.DETECTION_CAPABILITIES
            }
        }
