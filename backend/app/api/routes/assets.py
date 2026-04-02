from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import Asset
from app.repositories.base import BaseRepository
from app.schemas.common import ApiResponse
from app.schemas.entities import AssetCreate, AssetUpdate

router = APIRouter(prefix="/assets", tags=["assets"])


@router.get("")
def list_assets(db: Session = Depends(get_db)):
    items = BaseRepository(db, Asset).list()
    return ApiResponse(data=jsonable_encoder(items))


@router.get("/{asset_id}")
def get_asset(asset_id: int, db: Session = Depends(get_db)):
    item = BaseRepository(db, Asset).get(asset_id)
    if not item:
        raise HTTPException(status_code=404, detail="asset not found")
    return ApiResponse(data=jsonable_encoder(item))


@router.post("")
def create_asset(payload: AssetCreate, db: Session = Depends(get_db)):
    item = BaseRepository(db, Asset).create(**payload.model_dump())
    return ApiResponse(data=jsonable_encoder(item))


@router.put("/{asset_id}")
def update_asset(asset_id: int, payload: AssetUpdate, db: Session = Depends(get_db)):
    item = BaseRepository(db, Asset).update(asset_id, **payload.model_dump())
    if not item:
        raise HTTPException(status_code=404, detail="asset not found")
    return ApiResponse(data=jsonable_encoder(item))


@router.delete("/{asset_id}")
def delete_asset(asset_id: int, db: Session = Depends(get_db)):
    success = BaseRepository(db, Asset).delete(asset_id)
    if not success:
        raise HTTPException(status_code=404, detail="asset not found")
    return ApiResponse(data={"deleted": True})
