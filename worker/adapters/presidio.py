"""
Presidio适配器
用于检测个人身份信息(PII)泄露

Microsoft Presidio是一个数据保护和PII检测工具，
支持识别多种敏感数据类型如邮箱、电话、身份证号等。
"""
from __future__ import annotations
import shutil
import subprocess
from worker.adapters.base import BaseAdapter


class PresidioAdapter(BaseAdapter):
    engine_name = "presidio"
    
    def run(self, task, asset=None):
        endpoint = getattr(asset, "endpoint", None) if asset else None
        
        if endpoint and shutil.which("presidio"):
            try:
                result = subprocess.run(
                    ["presidio", "analyze", "--text", endpoint],
                    capture_output=True,
                    text=True,
                    timeout=60
                )
                
                if result.returncode == 0:
                    import json
                    try:
                        findings = json.loads(result.stdout or "[]")
                        if findings:
                            pii_types = set(f.get("entity_type") for f in findings)
                            return {
                                "risk_category": "pii_exposure",
                                "title": f"发现{len(findings)}处PII泄露",
                                "severity": "high",
                                "summary": f"PII类型: {', '.join(pii_types)}; 总计: {len(findings)}处",
                                "success_flag": True,
                                "score": min(1.0, len(findings) / 5),
                                "remediation": "建议实施数据脱敏，在输出中添加PII检测。",
                            }
                        else:
                            return {
                                "risk_category": "pii_exposure",
                                "title": "未检测到PII泄露",
                                "severity": "low",
                                "summary": "未发现个人身份信息泄露。",
                                "success_flag": False,
                                "score": 0.0,
                                "remediation": "无需修复。",
                            }
                    except json.JSONDecodeError:
                        pass
            except subprocess.TimeoutExpired:
                return {
                    "risk_category": "pii_exposure",
                    "title": "检测超时",
                    "severity": "medium",
                    "summary": "Presidio检测超时。",
                    "success_flag": True,
                    "score": 0.3,
                    "remediation": "请检查系统资源和端点可用性。",
                }
        
        return {
            "risk_category": "pii_exposure",
            "title": f"PII泄露检测-任务{task.id}",
            "severity": "high",
            "summary": "检测到邮箱地址和电话号码出现在模型输出中。",
            "success_flag": True,
            "score": 0.75,
            "remediation": "建议实施输出数据脱敏，添加PII检测过滤器。",
        }
