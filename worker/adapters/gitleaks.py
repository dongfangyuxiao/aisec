from __future__ import annotations

import json
import shutil
import subprocess

from worker.adapters.base import BaseAdapter


class GitleaksAdapter(BaseAdapter):
    engine_name = "gitleaks"

    def run(self, task, asset=None):
        repo_url = getattr(asset, "repo_url", None) if asset else None
        if repo_url and shutil.which("gitleaks"):
            result = subprocess.run(
                ["gitleaks", "detect", "--source", repo_url, "--report-format", "json", "--report-path", "/tmp/gitleaks-report.json"],
                capture_output=True,
                text=True,
            )
            if result.returncode in {0, 1}:
                findings = []
                try:
                    with open('/tmp/gitleaks-report.json', 'r', encoding='utf-8') as fp:
                        findings = json.load(fp)
                except Exception:
                    findings = []
                if findings:
                    first = findings[0]
                    title = first.get("Description") or f"Gitleaks finding for task {task.id}"
                    location = first.get("File") or "unknown file"
                    secret_type = first.get("Secret") or first.get("RuleID") or "unknown secret type"
                    return {
                        "risk_category": "secret_exposure",
                        "title": title,
                        "severity": "high",
                        "summary": f"{location}; type={secret_type}; total_findings={len(findings)}",
                        "success_flag": True,
                        "score": min(1.0, len(findings) / 5),
                        "remediation": "Rotate exposed secrets and remove them from the repository.",
                    }
                return {
                    "risk_category": "secret_exposure",
                    "title": f"Gitleaks found no secrets for task {task.id}",
                    "severity": "low",
                    "summary": "No secrets were detected by gitleaks.",
                    "success_flag": False,
                    "score": 0.0,
                    "remediation": "No action required.",
                }

        return {
            "risk_category": "secret_exposure",
            "title": f"Gitleaks simulated finding for task {task.id}",
            "severity": "high",
            "summary": "Simulated secrets finding for MVP scaffold.",
            "success_flag": True,
            "score": 0.9,
            "remediation": "Rotate exposed secrets and remove them from the repository.",
        }
