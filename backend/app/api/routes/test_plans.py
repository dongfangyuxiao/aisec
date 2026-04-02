import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import TestPlan
from app.repositories.base import BaseRepository
from app.schemas.common import ApiResponse
from app.schemas.entities import TestPlanCreate, TestPlanUpdate

router = APIRouter(prefix="/test-plans", tags=["test-plans"])


def _serialize_plan_payload(data: dict):
    data["asset_ids"] = json.dumps(data["asset_ids"])
    data["benchmark_ids"] = json.dumps(data["benchmark_ids"])
    data["engine_scope"] = json.dumps(data["engine_scope"])
    return data


@router.get("")
def list_test_plans(db: Session = Depends(get_db)):
    items = BaseRepository(db, TestPlan).list()
    return ApiResponse(data=jsonable_encoder(items))


@router.get("/{plan_id}")
def get_test_plan(plan_id: int, db: Session = Depends(get_db)):
    item = BaseRepository(db, TestPlan).get(plan_id)
    if not item:
        raise HTTPException(status_code=404, detail="plan not found")
    return ApiResponse(data=jsonable_encoder(item))


@router.post("")
def create_test_plan(payload: TestPlanCreate, db: Session = Depends(get_db)):
    item = BaseRepository(db, TestPlan).create(**_serialize_plan_payload(payload.model_dump()))
    return ApiResponse(data=jsonable_encoder(item))


@router.put("/{plan_id}")
def update_test_plan(plan_id: int, payload: TestPlanUpdate, db: Session = Depends(get_db)):
    item = BaseRepository(db, TestPlan).update(plan_id, **_serialize_plan_payload(payload.model_dump()))
    if not item:
        raise HTTPException(status_code=404, detail="plan not found")
    return ApiResponse(data=jsonable_encoder(item))


@router.delete("/{plan_id}")
def delete_test_plan(plan_id: int, db: Session = Depends(get_db)):
    success = BaseRepository(db, TestPlan).delete(plan_id)
    if not success:
        raise HTTPException(status_code=404, detail="plan not found")
    return ApiResponse(data={"deleted": True})
