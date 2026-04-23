"""
AI Infra Guard - AI 基础设施漏洞扫描适配器

支持扫描 57+ AI 框架组件，识别已知 CVE 漏洞
包括: Ollama, ComfyUI, vLLM, n8n, Triton Inference Server 等
"""

import json
import os
import subprocess
import tempfile
import yaml
from typing import Dict, List, Optional, Any
from ..base import BaseAdapter


class AIInfraScannerAdapter(BaseAdapter):
    """
    AI Infra Guard 漏洞扫描适配器
    
    通过指纹识别检测 AI 组件并匹配 CVE 漏洞数据库
    """
    engine_name = "ai_infra_scanner"
    
    # 支持的 AI 组件列表
    SUPPORTED_COMPONENTS = [
        "ollama", "comfyui", "vllm", "n8n", "triton",
        "mlflow", "bentoml", "fastchat", "gradio", "jupyter",
        "huggingface", "open-webui", "dify", "flowise", "anythingllm",
        # 更多组件...
    ]
    
    def __init__(self, data_dir: str = None):
        """
        初始化适配器
        
        Args:
            data_dir: AI-Infra-Guard 数据目录路径
        """
        if data_dir is None:
            data_dir = os.path.join(os.path.dirname(__file__), "data")
        self.data_dir = data_dir
        self.fingerprints_dir = os.path.join(data_dir, "fingerprints")
        self.vuln_dir = os.path.join(data_dir, "vuln")
        
    def run(self, task, asset=None) -> Dict[str, Any]:
        """
        执行 AI Infra 漏洞扫描
        
        Args:
            task: 测试任务对象
            asset: 资产对象，包含 endpoint 等信息
        
        Returns:
            标准化的扫描结果
        """
        endpoint = getattr(asset, "endpoint", None) if asset else None
        
        if not endpoint:
            return self._create_error_result("未提供目标端点")
        
        # 加载指纹数据库
        fingerprints = self._load_fingerprints()
        
        # 执行扫描（模拟或实际）
        scan_results = self._scan_target(endpoint, fingerprints)
        
        # 归一化结果
        return self._normalize_results(scan_results, endpoint)
    
    def _load_fingerprints(self) -> Dict[str, Any]:
        """加载指纹数据库"""
        fingerprints = {}
        if not os.path.exists(self.fingerprints_dir):
            return fingerprints
            
        for filename in os.listdir(self.fingerprints_dir):
            if filename.endswith('.yaml') or filename.endswith('.yml'):
                filepath = os.path.join(self.fingerprints_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = yaml.safe_load(f)
                        if data and 'info' in data:
                            name = data['info'].get('name', filename.replace('.yaml', ''))
                            fingerprints[name] = data
                except Exception as e:
                    print(f"加载指纹失败 {filename}: {e}")
        return fingerprints
    
    def _load_vulnerabilities(self, component_name: str) -> List[Dict]:
        """加载指定组件的 CVE 漏洞信息"""
        vuln_file = os.path.join(self.vuln_dir, component_name)
        if not os.path.exists(vuln_file):
            return []
        
        vulnerabilities = []
        try:
            for filename in os.listdir(vuln_file):
                if filename.endswith('.yaml') or filename.endswith('.yml'):
                    filepath = os.path.join(vuln_file, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = yaml.safe_load(f)
                        if data:
                            vulnerabilities.append(data)
        except Exception as e:
            print(f"加载漏洞信息失败 {component_name}: {e}")
        return vulnerabilities
    
    def _scan_target(self, endpoint: str, fingerprints: Dict) -> List[Dict]:
        """
        扫描目标端点

        发送 HTTP 请求并匹配指纹规则
        """
        import requests
        from urllib.parse import urljoin

        results = []
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'AI-Infra-Guard/1.0'
        })

        for name, fp_data in fingerprints.items():
            http_rules = fp_data.get('http', [])
            for rule in http_rules:
                try:
                    method = rule.get('method', 'GET')
                    path = rule.get('path', '/')
                    url = urljoin(endpoint, path)

                    # 发送 HTTP 请求
                    response = session.request(
                        method=method,
                        url=url,
                        timeout=10,
                        verify=False,
                        allow_redirects=True
                    )

                    # 匹配指纹规则
                    if self._match_fingerprint(response, rule):
                        # 提取版本信息
                        version = self._extract_version(response, fp_data.get('version', []))

                        # 加载漏洞信息
                        vulns = self._load_vulnerabilities(name)

                        results.append({
                            'component': name,
                            'version': version,
                            'fingerprint': fp_data.get('info', {}),
                            'vulnerabilities': vulns,
                            'severity': self._calculate_severity(vulns),
                            'url': url
                        })
                        break

                except Exception as e:
                    # 请求失败，继续下一个
                    continue

        return results

    def _match_fingerprint(self, response, rule: Dict) -> bool:
        """
        匹配 HTTP 响应与指纹规则

        支持的匹配器:
        - body="text" - 响应体包含文本
        - status=200 - 状态码匹配
        - header="X-Powered-By: Express" - 响应头匹配
        """
        matchers = rule.get('matchers', [])
        if not matchers:
            return False

        for matcher in matchers:
            # 解析匹配器 DSL
            if 'body=' in matcher:
                # 提取引号内的内容
                text = matcher.split('body=')[1].strip('"\'')
                if text not in response.text:
                    return False

            elif 'status=' in matcher:
                status = int(matcher.split('status=')[1])
                if response.status_code != status:
                    return False

            elif 'header=' in matcher:
                header_match = matcher.split('header=')[1].strip('"\'')
                if ':' in header_match:
                    header_name, header_value = header_match.split(':', 1)
                    header_name = header_name.strip()
                    header_value = header_value.strip()
                    if response.headers.get(header_name) != header_value:
                        return False

        return True

    def _extract_version(self, response, version_rules: List[Dict]) -> Optional[str]:
        """
        从 HTTP 响应中提取版本信息
        """
        import re

        for rule in version_rules:
            try:
                method = rule.get('method', 'GET')
                part = rule.get('extractor', {}).get('part', 'body')
                regex = rule.get('extractor', {}).get('regex', '')
                group = rule.get('extractor', {}).get('group', 1)

                if part == 'body':
                    text = response.text
                elif part == 'header':
                    text = str(response.headers)
                else:
                    continue

                match = re.search(regex, text)
                if match and len(match.groups()) >= group:
                    return match.group(group)
            except Exception:
                continue

        return None
    
    def _calculate_severity(self, vulnerabilities: List[Dict]) -> str:
        """根据漏洞计算严重程度"""
        if not vulnerabilities:
            return "info"
        
        severities = []
        for vuln in vulnerabilities:
            for v in vuln.get('vulnerability', []):
                severity = v.get('severity', 'low').lower()
                severities.append(severity)
        
        if 'critical' in severities:
            return 'critical'
        elif 'high' in severities:
            return 'high'
        elif 'medium' in severities:
            return 'medium'
        return 'low'
    
    def _normalize_results(self, scan_results: List[Dict], endpoint: str) -> Dict[str, Any]:
        """归一化扫描结果为标准格式"""
        if not scan_results:
            return {
                "risk_category": "ai_infra_vulnerability",
                "title": "AI Infra 漏洞扫描",
                "severity": "info",
                "summary": f"扫描目标 {endpoint} 未发现已知 AI 组件或漏洞",
                "success_flag": False,
                "score": 0.0,
                "remediation": "无需修复",
                "metadata": {
                    "components_found": 0,
                    "vulnerabilities_found": 0,
                    "details": []
                }
            }
        
        # 计算总体风险评分
        severity_scores = {"critical": 1.0, "high": 0.8, "medium": 0.5, "low": 0.2, "info": 0.0}
        max_score = 0.0
        total_vulns = 0
        
        details = []
        for result in scan_results:
            severity = result.get('severity', 'low')
            score = severity_scores.get(severity, 0.0)
            max_score = max(max_score, score)
            
            vulns = result.get('vulnerabilities', [])
            for vuln_group in vulns:
                total_vulns += len(vuln_group.get('vulnerability', []))
            
            details.append({
                "component": result['component'],
                "severity": severity,
                "vulnerabilities": len(vulns)
            })
        
        severity_label = "low"
        if max_score >= 1.0:
            severity_label = "critical"
        elif max_score >= 0.8:
            severity_label = "high"
        elif max_score >= 0.5:
            severity_label = "medium"
        
        return {
            "risk_category": "ai_infra_vulnerability",
            "title": f"发现 {len(scan_results)} 个 AI 组件",
            "severity": severity_label,
            "summary": f"在目标 {endpoint} 上发现 {len(scan_results)} 个 AI 组件，共 {total_vulns} 个相关 CVE 漏洞",
            "success_flag": total_vulns > 0,
            "score": max_score,
            "remediation": self._generate_remediation(scan_results),
            "metadata": {
                "components_found": len(scan_results),
                "vulnerabilities_found": total_vulns,
                "endpoint": endpoint,
                "details": details
            }
        }
    
    def _generate_remediation(self, scan_results: List[Dict]) -> str:
        """生成修复建议"""
        recommendations = []
        for result in scan_results:
            component = result['component']
            vulns = result.get('vulnerabilities', [])
            if vulns:
                recommendations.append(f"组件 {component}: 请及时更新到最新版本")
        
        return "\n".join(recommendations) if recommendations else "建议定期检查组件版本"
    
    def _create_error_result(self, message: str) -> Dict[str, Any]:
        """创建错误结果"""
        return {
            "risk_category": "ai_infra_vulnerability",
            "title": "扫描失败",
            "severity": "error",
            "summary": message,
            "success_flag": False,
            "score": 0.0,
            "remediation": "请检查目标端点配置",
            "metadata": {"error": message}
        }
