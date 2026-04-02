from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import Dataset
from app.repositories.base import BaseRepository
from app.schemas.common import ApiResponse
from app.schemas.entities import DatasetCreate, DatasetUpdate

router = APIRouter(prefix="/datasets", tags=["datasets"])


@router.get("")
def list_datasets(db: Session = Depends(get_db)):
    items = BaseRepository(db, Dataset).list()
    return ApiResponse(data=jsonable_encoder(items))


@router.get("/{dataset_id}")
def get_dataset(dataset_id: int, db: Session = Depends(get_db)):
    item = BaseRepository(db, Dataset).get(dataset_id)
    if not item:
        raise HTTPException(status_code=404, detail="dataset not found")
    return ApiResponse(data=jsonable_encoder(item))


@router.post("")
def create_dataset(payload: DatasetCreate, db: Session = Depends(get_db)):
    item = BaseRepository(db, Dataset).create(**payload.model_dump())
    return ApiResponse(data=jsonable_encoder(item))


@router.put("/{dataset_id}")
def update_dataset(dataset_id: int, payload: DatasetUpdate, db: Session = Depends(get_db)):
    item = BaseRepository(db, Dataset).update(dataset_id, **payload.model_dump())
    if not item:
        raise HTTPException(status_code=404, detail="dataset not found")
    return ApiResponse(data=jsonable_encoder(item))


@router.delete("/{dataset_id}")
def delete_dataset(dataset_id: int, db: Session = Depends(get_db)):
    success = BaseRepository(db, Dataset).delete(dataset_id)
    if not success:
        raise HTTPException(status_code=404, detail="dataset not found")
    return ApiResponse(data={"deleted": True})
