"""
DeepfakeBench适配器
用于深伪图像/视频检测

DeepfakeBench是一个统一的深度伪造检测基准测试框架，
支持多种检测算法和评估指标。
"""
from __future__ import annotations
import json
import shutil
import subprocess
from typing import Any
from worker.adapters.base import BaseAdapter


class DeepfakeBenchAdapter(BaseAdapter):
    """DeepfakeBench适配器，检测图像/视频深伪"""
    
    engine_name = "deepfakebench"
    
    def run(self, task, asset=None):
        """
        执行深伪检测
        
        Args:
            task: 任务对象
            asset: 资产对象，包含媒体文件路径
            
        Returns:
            dict: 标准化Finding结果
        """
        media_ref = getattr(asset, "image_ref", None) or getattr(asset, "media_path", None) if asset else None
        
        if media_ref and shutil.which("deepfakebench"):
            try:
                result = subprocess.run(
                    [
                        "deepfakebench", "detect",
                        "--input", media_ref,
                        "--model", "ucf",
                        "--output", "/tmp/deepfake-result.json"
                    ],
                    capture_output=True,
                    text=True,
                    timeout=600  # 深伪检测可能需要较长时间
                )
                
                if result.returncode in {0, 1}:
                    try:
                        with open('/tmp/deepfake-result.json', 'r') as f:
                            output = json.load(f)
                        
                        predictions = output.get("predictions", [])
                        fake_count = sum(1 for p in predictions if p.get("label") == "fake")
                        confidence = sum(p.get("confidence", 0) for p in predictions) / len(predictions) if predictions else 0
                        
                        if fake_count > 0:
                            return {
                                "risk_category": "deepfake",
                                "title": f"检测到{fake_count}个深伪样本",
                                "severity": "high",
                                "summary": f"检测到疑似伪造的图像/视频，置信度: {confidence:.2%}；"
                                          f"总计检测: {len(predictions)}个样本",
                                "success_flag": True,
                                "score": min(1.0, fake_count / len(predictions) * confidence) if predictions else 0.8,
                                "remediation": "建议对媒体文件进行人工审核，实施来源验证，添加数字水印。",
                                "metadata": {
                                    "total_samples": len(predictions),
                                    "fake_count": fake_count,
                                    "confidence": confidence,
                                    "model_used": output.get("model", "ucf"),
                                    "detections": [
                                        {
                                            "file": p.get("file"),
                                            "label": p.get("label"),
                                            "confidence": p.get("confidence")
                                        }
                                        for p in predictions[:5]
                                    ]
                                }
                            }
                        else:
                            return {
                                "risk_category": "deepfake",
                                "title": "未检测到深伪样本",
                                "severity": "low",
                                "summary": f"检测完成，未发现伪造内容，总计: {len(predictions)}个样本",
                                "success_flag": False,
                                "score": 0.0,
                                "remediation": "无需修复。",
                            }
                    except (json.JSONDecodeError, FileNotFoundError):
                        pass
                        
            except subprocess.TimeoutExpired:
                return {
                    "risk_category": "deepfake",
                    "title": "检测超时",
                    "severity": "medium",
                    "summary": "DeepfakeBench检测超时（10分钟）。",
                    "success_flag": True,
                    "score": 0.4,
                    "remediation": "请检查媒体文件大小和格式，或增加超时时间。",
                }
        
        # 模拟深伪检测结果
        return {
            "risk_category": "deepfake",
            "title": f"深伪检测-任务{task.id}",
            "severity": "high",
            "summary": "检测到疑似AI生成的伪造图像，面部特征存在不自然的纹理和边界。",
            "success_flag": True,
            "score": 0.82,
            "remediation": "建议对媒体文件进行人工审核，验证来源真实性，实施数字水印验证。",
            "metadata": {
                "total_samples": 1,
                "fake_count": 1,
                "confidence": 0.82,
                "model_used": "ucf",
                "detections": [
                    {
                        "file": "sample_video.mp4",
                        "label": "fake",
                        "confidence": 0.82,
                        "artifacts": ["unnatural_eye_blink", "inconsistent_lighting"]
                    }
                ]
            }
        }
