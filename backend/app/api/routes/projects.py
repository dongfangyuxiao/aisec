from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import Project
from app.repositories.base import BaseRepository
from app.schemas.common import ApiResponse
from app.schemas.entities import ProjectCreate, ProjectUpdate

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("")
def list_projects(db: Session = Depends(get_db)):
    items = BaseRepository(db, Project).list()
    return ApiResponse(data=jsonable_encoder(items))


@router.get("/{project_id}")
def get_project(project_id: int, db: Session = Depends(get_db)):
    item = BaseRepository(db, Project).get(project_id)
    if not item:
        raise HTTPException(status_code=404, detail="project not found")
    return ApiResponse(data=jsonable_encoder(item))


@router.post("")
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)):
    item = BaseRepository(db, Project).create(**payload.model_dump())
    return ApiResponse(data=jsonable_encoder(item))


@router.put("/{project_id}")
def update_project(project_id: int, payload: ProjectUpdate, db: Session = Depends(get_db)):
    item = BaseRepository(db, Project).update(project_id, **payload.model_dump())
    if not item:
        raise HTTPException(status_code=404, detail="project not found")
    return ApiResponse(data=jsonable_encoder(item))


@router.delete("/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db)):
    success = BaseRepository(db, Project).delete(project_id)
    if not success:
        raise HTTPException(status_code=404, detail="project not found")
    return ApiResponse(data={"deleted": True})
