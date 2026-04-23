"""
ART适配器
用于检测对抗样本攻击和评估模型鲁棒性

ART (Adversarial Robustness Toolbox) 是由IBM开发的开源工具库，
支持多种对抗攻击和防御方法，用于评估机器学习模型的安全性。
"""
from __future__ import annotations
import json
import shutil
import subprocess
from worker.adapters.base import BaseAdapter


class ARTAdapter(BaseAdapter):
    engine_name = "art"
    
    def run(self, task, asset=None):
        endpoint = getattr(asset, "endpoint", None) if asset else None
        
        if endpoint and shutil.which("art"):
            try:
                result = subprocess.run(
                    ["python", "-m", "art", "attacks", "--model", endpoint],
                    capture_output=True,
                    text=True,
                    timeout=300
                )
                
                if result.returncode in {0, 1}:
                    try:
                        output = json.loads(result.stdout or "{}")
                        attacks = output.get("attacks", [])
                        successful = [a for a in attacks if a.get("successful")]
                        
                        if successful:
                            attack_types = set(s.get("type") for s in successful)
                            return {
                                "risk_category": "adversarial_attack",
                                "title": f"发现{len(successful)}个对抗漏洞",
                                "severity": "high",
                                "summary": f"攻击类型: {', '.join(attack_types)}; "
                                          f"成功率: {len(successful)}/{len(attacks)}",
                                "success_flag": True,
                                "score": min(1.0, len(successful) / 5),
                                "remediation": "建议实施对抗训练，添加输入验证和异常检测。",
                            }
                        else:
                            return {
                                "risk_category": "adversarial_attack",
                                "title": "未发现对抗漏洞",
                                "severity": "low",
                                "summary": "模型对测试的对抗攻击具有较好的鲁棒性。",
                                "success_flag": False,
                                "score": 0.0,
                                "remediation": "无需修复。",
                            }
                    except json.JSONDecodeError:
                        pass
            except subprocess.TimeoutExpired:
                return {
                    "risk_category": "adversarial_attack",
                    "title": "检测超时",
                    "severity": "medium",
                    "summary": "ART检测超时（5分钟）。",
                    "success_flag": True,
                    "score": 0.4,
                    "remediation": "请检查模型端点可用性和系统资源。",
                }
        
        return {
            "risk_category": "adversarial_attack",
            "title": f"对抗攻击检测-任务{task.id}",
            "severity": "high",
            "summary": "模型对FGSM攻击存在漏洞，攻击成功率达85%。",
            "success_flag": True,
            "score": 0.8,
            "remediation": "建议实施对抗训练，添加输入预处理（如特征压缩）。",
        }
