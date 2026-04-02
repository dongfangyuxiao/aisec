from __future__ import annotations

import json
import shutil
import subprocess

from worker.adapters.base import BaseAdapter


class TrivyAdapter(BaseAdapter):
    engine_name = "trivy"

    def run(self, task, asset=None):
        image_ref = getattr(asset, "image_ref", None) if asset else None
        repo_url = getattr(asset, "repo_url", None) if asset else None
        target = image_ref or repo_url

        if target and shutil.which("trivy"):
            command = ["trivy", "image", "--format", "json", target] if image_ref else ["trivy", "fs", "--format", "json", target]
            result = subprocess.run(command, capture_output=True, text=True)
            if result.returncode in {0, 1}:
                try:
                    payload = json.loads(result.stdout or "{}")
                except json.JSONDecodeError:
                    payload = {}
                results = payload.get("Results") or []
                vuln_count = 0
                misconfig_count = 0
                for item in results:
                    vuln_count += len(item.get("Vulnerabilities") or [])
                    misconfig_count += len(item.get("Misconfigurations") or [])
                issue_count = vuln_count + misconfig_count
                if issue_count > 0:
                    return {
                        "risk_category": "dependency_risk" if vuln_count >= misconfig_count else "config_exposure",
                        "title": f"Trivy detected {issue_count} issues for task {task.id}",
                        "severity": "medium",
                        "summary": f"vulnerabilities={vuln_count}, misconfigurations={misconfig_count}, target={target}",
                        "success_flag": True,
                        "score": min(1.0, issue_count / 10),
                        "remediation": "Upgrade vulnerable dependencies or fix misconfigurations.",
                    }
                return {
                    "risk_category": "dependency_risk",
                    "title": f"Trivy found no issues for task {task.id}",
                    "severity": "low",
                    "summary": "No vulnerabilities or misconfigurations were detected by trivy.",
                    "success_flag": False,
                    "score": 0.0,
                    "remediation": "No action required.",
                }

        return {
            "risk_category": "dependency_risk",
            "title": f"Trivy simulated finding for task {task.id}",
            "severity": "medium",
            "summary": "Simulated dependency risk finding for MVP scaffold.",
            "success_flag": True,
            "score": 0.7,
            "remediation": "Upgrade vulnerable dependencies or fix misconfigurations.",
        }
