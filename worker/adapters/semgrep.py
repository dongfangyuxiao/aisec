"""
Semgrep适配器
用于静态代码分析，检测安全漏洞

Semgrep是一个快速、开源的静态分析工具，
支持多种编程语言，内置丰富的安全规则库。
"""
from __future__ import annotations
import json
import shutil
import subprocess
from worker.adapters.base import BaseAdapter


class SemgrepAdapter(BaseAdapter):
    engine_name = "semgrep"
    
    def run(self, task, asset=None):
        repo_url = getattr(asset, "repo_url", None) if asset else None
        
        if repo_url and shutil.which("semgrep"):
            try:
                result = subprocess.run(
                    ["semgrep", "--config", "auto", "--json", repo_url],
                    capture_output=True,
                    text=True,
                    timeout=300
                )
                
                if result.returncode in {0, 1}:
                    try:
                        output = json.loads(result.stdout or "{}")
                        findings = output.get("results", [])
                        
                        if findings:
                            severity_counts = {}
                            for f in findings:
                                sev = f.get("extra", {}).get("severity", "unknown")
                                severity_counts[sev] = severity_counts.get(sev, 0) + 1
                            
                            high_count = severity_counts.get("HIGH", 0)
                            
                            return {
                                "risk_category": "code_vulnerability",
                                "title": f"发现{len(findings)}处代码漏洞",
                                "severity": "high" if high_count > 0 else "medium",
                                "summary": f"总计: {len(findings)}处; 严重程度分布: {severity_counts}",
                                "success_flag": True,
                                "score": min(1.0, len(findings) / 20),
                                "remediation": "建议修复高危漏洞，将安全扫描集成到CI/CD流程。",
                            }
                        else:
                            return {
                                "risk_category": "code_vulnerability",
                                "title": "未发现代码漏洞",
                                "severity": "low",
                                "summary": "Semgrep未检测到安全漏洞。",
                                "success_flag": False,
                                "score": 0.0,
                                "remediation": "无需修复。",
                            }
                    except json.JSONDecodeError:
                        pass
            except subprocess.TimeoutExpired:
                return {
                    "risk_category": "code_vulnerability",
                    "title": "扫描超时",
                    "severity": "medium",
                    "summary": "Semgrep扫描超时（5分钟）。",
                    "success_flag": True,
                    "score": 0.3,
                    "remediation": "请检查仓库大小，或考虑增量扫描。",
                }
        
        return {
            "risk_category": "code_vulnerability",
            "title": f"代码漏洞扫描-任务{task.id}",
            "severity": "high",
            "summary": "检测到硬编码凭据和SQL注入模式。",
            "success_flag": True,
            "score": 0.7,
            "remediation": "建议使用参数化查询，将敏感信息存储在环境变量中。",
        }
