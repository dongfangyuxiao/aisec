from datetime import UTC, datetime
from typing import Iterable

from sqlalchemy.orm import Session

from app.models.entities import Finding, Report, TestRun, TestTask


class ExecutionService:
    def __init__(self, db: Session):
        self.db = db

    def create_run(self, plan_id: int, project_id: int, trigger_type: str = "manual") -> TestRun:
        run = TestRun(plan_id=plan_id, project_id=project_id, trigger_type=trigger_type, status="queued")
        self.db.add(run)
        self.db.commit()
        self.db.refresh(run)
        return run

    def create_tasks(self, run_id: int, project_id: int, asset_ids: Iterable[int], benchmark_ids: Iterable[int], engines: Iterable[str]):
        tasks = []
        for asset_id in asset_ids:
            for benchmark_id in benchmark_ids:
                for engine in engines:
                    task = TestTask(
                        run_id=run_id,
                        project_id=project_id,
                        asset_id=asset_id,
                        benchmark_id=benchmark_id,
                        engine_name=engine,
                        status="queued",
                    )
                    self.db.add(task)
                    tasks.append(task)
        self.db.commit()
        for task in tasks:
            self.db.refresh(task)
        return tasks

    def mark_task_running(self, task: TestTask):
        task.status = "running"
        task.started_at = datetime.now(UTC)
        self.db.commit()

    def mark_task_done(self, task: TestTask):
        task.status = "success"
        task.finished_at = datetime.now(UTC)
        self.db.commit()

    def mark_task_failed(self, task: TestTask):
        task.status = "failed"
        task.finished_at = datetime.now(UTC)
        self.db.commit()

    def create_finding(self, **kwargs) -> Finding:
        finding = Finding(**kwargs)
        self.db.add(finding)
        self.db.commit()
        self.db.refresh(finding)
        return finding

    def finalize_run(self, run: TestRun):
        tasks = self.db.query(TestTask).filter(TestTask.run_id == run.id).all()
        if tasks and all(task.status == "success" for task in tasks):
            run.status = "success"
        elif any(task.status == "failed" for task in tasks):
            run.status = "partial_success"
        else:
            run.status = "running"
        if run.status in {"success", "partial_success"}:
            run.finished_at = datetime.now(UTC)
        self.db.commit()
        return run

    def create_report(self, project_id: int, run_id: int, content: str, report_type: str = "run_summary") -> Report:
        report = Report(project_id=project_id, run_id=run_id, report_type=report_type, format="json", content=content)
        self.db.add(report)
        self.db.commit()
        self.db.refresh(report)
        return report
