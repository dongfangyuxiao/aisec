import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import Finding, Report, TestPlan, TestRun, TestTask
from app.schemas.common import ApiResponse
from app.schemas.entities import RunCreate
from app.services.execution import ExecutionService

router = APIRouter(tags=["runs"])


@router.get("/runs")
def list_runs(db: Session = Depends(get_db)):
    items = db.query(TestRun).order_by(TestRun.id.desc()).all()
    return ApiResponse(data=jsonable_encoder(items))


@router.get("/runs/{run_id}")
def get_run(run_id: int, db: Session = Depends(get_db)):
    item = db.query(TestRun).filter(TestRun.id == run_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="run not found")
    tasks = db.query(TestTask).filter(TestTask.run_id == item.id).order_by(TestTask.id.asc()).all()
    findings = db.query(Finding).filter(Finding.run_id == item.id).order_by(Finding.id.desc()).all()
    reports = db.query(Report).filter(Report.run_id == item.id).order_by(Report.id.desc()).all()
    return ApiResponse(
        data=jsonable_encoder({"run": item, "tasks": tasks, "findings": findings, "reports": reports})
    )


@router.get("/runs/{run_id}/tasks")
def list_tasks(run_id: int, db: Session = Depends(get_db)):
    items = db.query(TestTask).filter(TestTask.run_id == run_id).order_by(TestTask.id.asc()).all()
    return ApiResponse(data=jsonable_encoder(items))


@router.post("/test-plans/{plan_id}/run")
def run_test_plan(plan_id: int, payload: RunCreate, db: Session = Depends(get_db)):
    plan = db.query(TestPlan).filter(TestPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="plan not found")
    service = ExecutionService(db)
    run = service.create_run(plan_id=plan.id, project_id=plan.project_id, trigger_type=payload.trigger_type)
    service.create_tasks(
        run_id=run.id,
        project_id=plan.project_id,
        asset_ids=json.loads(plan.asset_ids),
        benchmark_ids=json.loads(plan.benchmark_ids),
        engines=json.loads(plan.engine_scope),
    )
    return ApiResponse(data=jsonable_encoder(run))
