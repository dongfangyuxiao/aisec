import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import Finding, Report, TestRun, TestTask
from app.schemas.common import ApiResponse
from app.schemas.reports import ReportGenerateRequest

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("")
def list_reports(db: Session = Depends(get_db)):
    items = db.query(Report).order_by(Report.id.desc()).all()
    return ApiResponse(data=jsonable_encoder(items))


@router.get("/{report_id}")
def get_report(report_id: int, db: Session = Depends(get_db)):
    item = db.query(Report).filter(Report.id == report_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="report not found")
    return ApiResponse(data=jsonable_encoder(item))


@router.post("/generate")
def generate_report(payload: ReportGenerateRequest, db: Session = Depends(get_db)):
    run = db.query(TestRun).filter(TestRun.id == payload.run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="run not found")
    tasks = db.query(TestTask).filter(TestTask.run_id == run.id).all()
    findings = db.query(Finding).filter(Finding.run_id == run.id).all()
    content = json.dumps(
        {
            "run": jsonable_encoder(run),
            "tasks": jsonable_encoder(tasks),
            "findings": jsonable_encoder(findings),
            "summary": {
                "taskCount": len(tasks),
                "findingCount": len(findings),
                "highFindingCount": len([f for f in findings if f.severity in {"high", "critical"}]),
            },
        },
        ensure_ascii=False,
    )
    report = Report(project_id=run.project_id, run_id=run.id, report_type=payload.report_type, format="json", content=content)
    db.add(report)
    db.commit()
    db.refresh(report)
    return ApiResponse(data=jsonable_encoder(report))
