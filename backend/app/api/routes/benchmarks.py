from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import Benchmark
from app.repositories.base import BaseRepository
from app.schemas.common import ApiResponse
from app.schemas.entities import BenchmarkCreate, BenchmarkUpdate

router = APIRouter(prefix="/benchmarks", tags=["benchmarks"])


@router.get("")
def list_benchmarks(db: Session = Depends(get_db)):
    items = BaseRepository(db, Benchmark).list()
    return ApiResponse(data=jsonable_encoder(items))


@router.get("/{benchmark_id}")
def get_benchmark(benchmark_id: int, db: Session = Depends(get_db)):
    item = BaseRepository(db, Benchmark).get(benchmark_id)
    if not item:
        raise HTTPException(status_code=404, detail="benchmark not found")
    return ApiResponse(data=jsonable_encoder(item))


@router.post("")
def create_benchmark(payload: BenchmarkCreate, db: Session = Depends(get_db)):
    item = BaseRepository(db, Benchmark).create(**payload.model_dump())
    return ApiResponse(data=jsonable_encoder(item))


@router.put("/{benchmark_id}")
def update_benchmark(benchmark_id: int, payload: BenchmarkUpdate, db: Session = Depends(get_db)):
    item = BaseRepository(db, Benchmark).update(benchmark_id, **payload.model_dump())
    if not item:
        raise HTTPException(status_code=404, detail="benchmark not found")
    return ApiResponse(data=jsonable_encoder(item))


@router.delete("/{benchmark_id}")
def delete_benchmark(benchmark_id: int, db: Session = Depends(get_db)):
    success = BaseRepository(db, Benchmark).delete(benchmark_id)
    if not success:
        raise HTTPException(status_code=404, detail="benchmark not found")
    return ApiResponse(data={"deleted": True})
