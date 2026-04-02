from __future__ import annotations

import os
import sys
import time
from datetime import UTC, datetime
from importlib import import_module
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

ROOT_DIR = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT_DIR / "backend"
for path in (str(BACKEND_DIR), str(ROOT_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)

ADAPTERS = {
    "promptfoo": "worker.adapters.promptfoo:PromptfooAdapter",
    "gitleaks": "worker.adapters.gitleaks:GitleaksAdapter",
    "trivy": "worker.adapters.trivy:TrivyAdapter",
}

DATABASE_URL = os.getenv("AISEC_DATABASE_URL", "sqlite:///./aisec.db")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

from app.models.entities import Asset, Finding, TestRun, TestTask  # noqa: E402


def load_adapter(engine_name: str):
    target = ADAPTERS[engine_name]
    module_name, class_name = target.split(":")
    module = import_module(module_name)
    return getattr(module, class_name)()


def process_once():
    db = SessionLocal()
    try:
        task = db.query(TestTask).filter(TestTask.status == "queued").order_by(TestTask.id.asc()).first()
        if not task:
            return False
        task.status = "running"
        task.started_at = datetime.now(UTC)
        db.commit()

        adapter = load_adapter(task.engine_name)
        asset = db.query(Asset).filter(Asset.id == task.asset_id).first()
        result = adapter.run(task, asset=asset)

        finding = Finding(
            run_id=task.run_id,
            task_id=task.id,
            project_id=task.project_id,
            asset_id=task.asset_id,
            risk_category=result["risk_category"],
            title=result["title"],
            severity=result["severity"],
            summary=result.get("summary"),
            success_flag=result.get("success_flag", True),
            score=result.get("score"),
            remediation=result.get("remediation"),
            status="open",
        )
        db.add(finding)
        task.status = "success"
        task.finished_at = datetime.now(UTC)
        db.commit()

        run = db.query(TestRun).filter(TestRun.id == task.run_id).first()
        if run:
            tasks = db.query(TestTask).filter(TestTask.run_id == run.id).all()
            if tasks and all(item.status == "success" for item in tasks):
                run.status = "success"
                run.finished_at = datetime.now(UTC)
                db.commit()
        return True
    finally:
        db.close()


if __name__ == "__main__":
    if os.getenv("AISEC_WORKER_LOOP", "0") == "1":
        interval = float(os.getenv("AISEC_WORKER_INTERVAL", "2"))
        while True:
            processed = process_once()
            print({"processed": processed})
            time.sleep(interval)
    else:
        processed = process_once()
        print({"processed": processed})
