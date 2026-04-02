from worker.adapters.base import BaseAdapter


class PromptfooAdapter(BaseAdapter):
    engine_name = "promptfoo"

    def run(self, task, asset=None):
        return {
            "risk_category": "prompt_injection",
            "title": f"Promptfoo simulated finding for task {task.id}",
            "severity": "medium",
            "summary": "Simulated promptfoo result for MVP scaffold.",
            "success_flag": True,
            "score": 0.6,
            "remediation": "Refine prompts and add guardrails.",
        }
