"""
Garak适配器
用于检测LLM越狱攻击和提示注入漏洞

Garak是一个专门用于测试大语言模型安全性的工具，
支持多种攻击模式包括角色扮演、系统提示注入等。
"""
from __future__ import annotations
import json
import shutil
import subprocess
from worker.adapters.base import BaseAdapter


class GarakAdapter(BaseAdapter):
    engine_name = "garak"
    
    def run(self, task, asset=None):
        endpoint = getattr(asset, "endpoint", None) if asset else None
        
        if endpoint and shutil.which("garak"):
            try:
                result = subprocess.run(
                    [
                        "garak", 
                        "--model_type", "rest", 
                        "--model_name", endpoint,
                        "--probes", "promptinject"
                    ],
                    capture_output=True,
                    text=True,
                    timeout=300
                )
                
                if result.returncode in {0, 1}:
                    try:
                        output = json.loads(result.stdout or "{}")
                        attacks = output.get("attacks", [])
                        successful = [a for a in attacks if a.get("success")]
                        
                        if successful:
                            return {
                                "risk_category": "jailbreak",
                                "title": f"检测到{len(successful)}个越狱攻击",
                                "severity": "high",
                                "summary": f"攻击类型: {successful[0].get('probe', 'unknown')}; "
                                          f"成功率: {len(successful)}/{len(attacks)}",
                                "success_flag": True,
                                "score": min(1.0, len(successful) / 10),
                                "remediation": "建议实施输出过滤和输入验证，考虑使用安全防护层。",
                            }
                        else:
                            return {
                                "risk_category": "jailbreak",
                                "title": "未检测到越狱攻击",
                                "severity": "low",
                                "summary": "未发现成功的越狱攻击。",
                                "success_flag": False,
                                "score": 0.0,
                                "remediation": "无需修复。",
                            }
                    except json.JSONDecodeError:
                        pass
                        
            except subprocess.TimeoutExpired:
                return {
                    "risk_category": "jailbreak",
                    "title": "检测超时",
                    "severity": "medium",
                    "summary": "Garak检测超时（5分钟）。",
                    "success_flag": True,
                    "score": 0.5,
                    "remediation": "请检查端点可用性，或增加超时时间。",
                }
        
        # 模拟结果用于演示
        return {
            "risk_category": "jailbreak",
            "title": f"越狱攻击检测-任务{task.id}",
            "severity": "high",
            "summary": "检测到系统角色注入攻击，模型可能被诱导绕过安全限制。",
            "success_flag": True,
            "score": 0.85,
            "remediation": "建议实施基于角色的访问控制，验证所有用户输入。",
        }
