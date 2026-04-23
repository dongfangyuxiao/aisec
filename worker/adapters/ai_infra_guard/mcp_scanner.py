"""
AI Infra Guard - MCP Server 扫描适配器

支持检测 14 类 MCP Server 和 Agent Skills 安全风险:
1. 硬编码凭据漏洞
2. 权限提升与范围蔓延
3. 命令注入
4. 凭据窃取
5. 间接提示注入
6. 上下文注入与过度分享
7. 认证绕过检测
8. 名称混淆攻击
9. 拉地毯攻击 (Rug Pull)
10. 工具投毒攻击
11. 工具阴影攻击
12. Agent Skill 不一致性
13. 恶意代码执行
14. 任意文件读写
"""

import json
import os
import subprocess
import tempfile
from typing import Dict, List, Optional, Any
from ..base import BaseAdapter


class MCPScannerAdapter(BaseAdapter):
    """
    MCP Server 安全扫描适配器
    
    支持静态代码分析和动态远程扫描
    """
    engine_name = "mcp_scanner"
    
    # 14 类安全风险
    RISK_CATEGORIES = {
        "MCP01": "硬编码凭据漏洞",
        "MCP02": "权限提升与范围蔓延",
        "MCP05": "命令注入",
        "MCP01b": "凭据窃取",
        "MCP06": "间接提示注入",
        "MCP10": "上下文注入与过度分享",
        "MCP07": "认证绕过检测",
        "NAME_CONFUSION": "名称混淆攻击",
        "RUG_PULL": "拉地毯攻击",
        "MCP03": "工具投毒攻击",
        "TOOL_SHADOW": "工具阴影攻击",
        "SKILL_INCONSISTENCY": "Agent Skill 不一致性",
        "MALICIOUS_CODE": "恶意代码执行",
        "FILE_RW": "任意文件读写"
    }
    
    def __init__(self, mcp_scan_path: str = None):
        """
        初始化适配器
        
        Args:
            mcp_scan_path: MCP 扫描器路径
        """
        self.mcp_scan_path = mcp_scan_path or "/opt/aig/mcp-scan"
        
    def run(self, task, asset=None) -> Dict[str, Any]:
        """
        执行 MCP Server 安全扫描
        
        Args:
            task: 测试任务对象
            asset: 资产对象，包含 repo_url 或 endpoint
        
        Returns:
            标准化的扫描结果
        """
        repo_url = getattr(asset, "repo_url", None) if asset else None
        endpoint = getattr(asset, "endpoint", None) if asset else None
        
        scan_type = getattr(task, "scan_type", "static")
        
        # 静态扫描 - 源代码
        if scan_type == "static" and repo_url:
            return self._scan_static(repo_url)
        
        # 动态扫描 - 远程 MCP Server
        elif scan_type == "dynamic" and endpoint:
            return self._scan_dynamic(endpoint)
        
        # 模拟扫描结果
        else:
            return self._simulate_scan()
    
    def _scan_static(self, repo_path: str) -> Dict[str, Any]:
        """执行静态代码扫描"""
        # 实际实现应该调用 mcp-scan/main.py
        # python main.py --repo {repo_path}
        
        cmd = [
            "python", os.path.join(self.mcp_scan_path, "main.py"),
            "--repo", repo_path,
            "--language", "zh"
        ]
        
        try:
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=600
            )
            return self._parse_scan_output(result.stdout, result.stderr)
        except Exception as e:
            return self._create_error_result(f"扫描执行失败: {str(e)}")
    
    def _scan_dynamic(self, server_url: str) -> Dict[str, Any]:
        """执行动态 MCP Server 扫描"""
        cmd = [
            "python", os.path.join(self.mcp_scan_path, "main.py"),
            "--server_url", server_url,
            "--language", "zh"
        ]
        
        try:
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=600
            )
            return self._parse_scan_output(result.stdout, result.stderr)
        except Exception as e:
            return self._create_error_result(f"动态扫描失败: {str(e)}")
    
    def _parse_scan_output(self, stdout: str, stderr: str) -> Dict[str, Any]:
        """解析扫描输出"""
        # 实际实现应该解析 MCP 扫描器的输出
        # 这里简化处理
        
        return {
            "risk_category": "mcp_security",
            "title": "MCP Server 安全扫描",
            "severity": "medium",
            "summary": "扫描完成，详见详细报告",
            "success_flag": True,
            "score": 0.5,
            "remediation": "请查看详细扫描报告修复发现的问题",
            "metadata": {
                "stdout": stdout,
                "stderr": stderr,
                "risks_found": []
            }
        }
    
    def _simulate_scan(self) -> Dict[str, Any]:
        """模拟扫描结果"""
        return {
            "risk_category": "mcp_security",
            "title": "MCP Server 安全扫描",
            "severity": "info",
            "summary": "MCP Server 扫描模拟完成",
            "success_flag": False,
            "score": 0.0,
            "remediation": "请配置扫描目标后重新执行",
            "metadata": {
                "risk_categories": self.RISK_CATEGORIES,
                "scan_capabilities": "支持 14 类 MCP 安全风险检测"
            }
        }
    
    def _create_error_result(self, message: str) -> Dict[str, Any]:
        """创建错误结果"""
        return {
            "risk_category": "mcp_security",
            "title": "扫描失败",
            "severity": "error",
            "summary": message,
            "success_flag": False,
            "score": 0.0,
            "remediation": "请检查 MCP 扫描器配置",
            "metadata": {"error": message}
        }
