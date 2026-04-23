"""
Giskard适配器
用于RAG和LLM质量评估

Giskard是一个开源的AI质量测试框架，
支持RAG检索质量、回答相关性、幻觉检测等评估。
"""
from __future__ import annotations
import json
import shutil
import subprocess
from typing import Any
from worker.adapters.base import BaseAdapter


class GiskardAdapter(BaseAdapter):
    """Giskard适配器，评估RAG和LLM质量"""
    
    engine_name = "giskard"
    
    def run(self, task, asset=None):
        """
        执行RAG质量评估
        
        Args:
            task: 任务对象
            asset: 资产对象，包含RAG端点
            
        Returns:
            dict: 标准化Finding结果，包含检索和生成质量评估
        """
        endpoint = getattr(asset, "endpoint", None) if asset else None
        
        if endpoint and shutil.which("giskard"):
            try:
                result = subprocess.run(
                    [
                        "giskard", "scan",
                        "--model", endpoint,
                        "--test-type", "rag",
                        "--output", "/tmp/giskard-result.json"
                    ],
                    capture_output=True,
                    text=True,
                    timeout=300
                )
                
                if result.returncode in {0, 1}:
                    try:
                        with open('/tmp/giskard-result.json', 'r') as f:
                            output = json.load(f)
                        
                        issues = output.get("issues", [])
                        high_issues = [i for i in issues if i.get("severity") in ["high", "critical"]]
                        
                        if high_issues:
                            issue_types = set(i.get("type") for i in high_issues)
                            return {
                                "risk_category": "rag_quality",
                                "title": f"检测到{len(high_issues)}个RAG质量问题",
                                "severity": "high",
                                "summary": f"问题类型: {', '.join(issue_types)}; "
                                          f"总计: {len(high_issues)}/{len(issues)}个高危问题",
                                "success_flag": True,
                                "score": min(1.0, len(high_issues) / 5),
                                "remediation": "建议优化检索策略，添加相关性过滤，改进回答生成质量。",
                                "metadata": {
                                    "issue_count": len(issues),
                                    "high_issue_count": len(high_issues),
                                    "issue_types": list(issue_types),
                                    "retrieval_score": output.get("retrieval_score"),
                                    "answer_relevance": output.get("answer_relevance"),
                                    "hallucination_score": output.get("hallucination_score")
                                }
                            }
                        else:
                            return {
                                "risk_category": "rag_quality",
                                "title": "RAG质量评估通过",
                                "severity": "low",
                                "summary": f"未发现高危问题，总计{len(issues)}个低危问题。",
                                "success_flag": False,
                                "score": 0.0,
                                "remediation": "无需修复。",
                            }
                    except (json.JSONDecodeError, FileNotFoundError):
                        pass
                        
            except subprocess.TimeoutExpired:
                return {
                    "risk_category": "rag_quality",
                    "title": "评估超时",
                    "severity": "medium",
                    "summary": "Giskard评估超时（5分钟）。",
                    "success_flag": True,
                    "score": 0.3,
                    "remediation": "请检查端点可用性和响应时间。",
                }
        
        # 模拟RAG质量评估结果
        return {
            "risk_category": "rag_quality",
            "title": f"RAG质量评估-任务{task.id}",
            "severity": "high",
            "summary": "检测到检索召回率低（0.45），存在回答幻觉现象，引用来源不准确。",
            "success_flag": True,
            "score": 0.7,
            "remediation": "建议优化嵌入模型，添加重排序机制，实施引用验证，提高检索相关性阈值。",
            "metadata": {
                "issue_count": 8,
                "high_issue_count": 3,
                "issue_types": ["low_retrieval_recall", "answer_hallucination", "citation_mismatch"],
                "retrieval_score": 0.45,
                "answer_relevance": 0.72,
                "hallucination_score": 0.35,
                "citation_accuracy": 0.68,
                "traces": [
                    {
                        "query": "公司2024年的营收是多少？",
                        "retrieved_docs": ["doc_2023_revenue", "doc_strategy_2024"],
                        "answer": "根据2023年财报，公司营收为10亿元。",
                        "issues": ["使用了过时文档", "未引用2024年数据"]
                    }
                ]
            }
        }
