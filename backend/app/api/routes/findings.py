from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import Finding
from app.schemas.common import ApiResponse
from app.schemas.entities import FindingStatusUpdate

router = APIRouter(prefix="/findings", tags=["findings"])


@router.get("")
def list_findings(db: Session = Depends(get_db)):
    items = db.query(Finding).order_by(Finding.id.desc()).all()
    return ApiResponse(data=jsonable_encoder(items))


@router.put("/{finding_id}/status")
def update_finding_status(finding_id: int, payload: FindingStatusUpdate, db: Session = Depends(get_db)):
    item = db.query(Finding).filter(Finding.id == finding_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="finding not found")
    item.status = payload.status
    db.commit()
    db.refresh(item)
    return ApiResponse(data=jsonable_encoder(item))
