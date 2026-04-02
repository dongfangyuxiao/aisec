from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import Asset, Finding, Project, TestRun
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary")
def dashboard_summary(db: Session = Depends(get_db)):
    project_count = db.query(Project).count()
    asset_count = db.query(Asset).count()
    run_count = db.query(TestRun).count()
    high_finding_count = db.query(Finding).filter(Finding.severity.in_(["high", "critical"])).count()
    return ApiResponse(
        data=jsonable_encoder(
            {
                "projectCount": project_count,
                "assetCount": asset_count,
                "runCount": run_count,
                "highFindingCount": high_finding_count,
            }
        )
    )
