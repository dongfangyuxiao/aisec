"""
周期任务路由
定时任务管理和执行
"""
from datetime import UTC, datetime
from fastapi import APIRouter, Depends, HTTPException, Header
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.core.auth import get_current_user, check_permission
from app.models.entities import ScheduledTask, AuditLog
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/scheduler", tags=["scheduler"])


def validate_cron(cron: str) -> bool:
    """验证Cron表达式"""
    parts = cron.split()
    if len(parts) != 5:
        return False
    return True


@router.get("")
def list_scheduled_tasks(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
    project_id: Optional[int] = None,
):
    """获取周期任务列表"""
    if not authorization:
        raise HTTPException(status_code=401, detail="not authenticated")
    
    token = authorization.replace("Bearer ", "")
    current_user = get_current_user(db, token)
    
    if not current_user:
        raise HTTPException(status_code=401, detail="invalid token")
    
    query = db.query(ScheduledTask)
    if project_id:
        query = query.filter(ScheduledTask.project_id == project_id)
    
    items = query.order_by(ScheduledTask.id.desc()).all()
    return ApiResponse(data=jsonable_encoder(items))


@router.post("")
def create_scheduled_task(
    project_id: int,
    plan_id: int,
    name: str,
    cron_expression: str,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    """创建周期任务"""
    if not authorization:
        raise HTTPException(status_code=401, detail="not authenticated")
    
    token = authorization.replace("Bearer ", "")
    current_user = get_current_user(db, token)
    
    if not current_user or not check_permission(current_user, "plan", "update"):
        raise HTTPException(status_code=403, detail="permission denied")
    
    if not validate_cron(cron_expression):
        raise HTTPException(status_code=400, detail="invalid cron expression")
    
    task = ScheduledTask(
        project_id=project_id,
        plan_id=plan_id,
        name=name,
        cron_expression=cron_expression,
        created_by=current_user.id,
        next_run=datetime.now(UTC),  # 简化处理，实际应计算下次执行时间
    )
    db.add(task)
    db.flush()
    
    # 记录审计日志
    log = AuditLog(
        user_id=current_user.id,
        action="create",
        resource_type="scheduled_task",
        resource_id=task.id,
        new_data={"name": name, "cron": cron_expression},
    )
    db.add(log)
    db.commit()
    
    return ApiResponse(data=jsonable_encoder(task))


@router.put("/{task_id}/status")
def update_task_status(
    task_id: int,
    status: str,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    """更新任务状态"""
    if not authorization:
        raise HTTPException(status_code=401, detail="not authenticated")
    
    token = authorization.replace("Bearer ", "")
    current_user = get_current_user(db, token)
    
    if not current_user:
        raise HTTPException(status_code=401, detail="invalid token")
    
    task = db.query(ScheduledTask).filter(ScheduledTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="task not found")
    
    old_status = task.status
    task.status = status
    task.updated_at = datetime.now(UTC)
    db.commit()
    
    # 记录审计日志
    log = AuditLog(
        user_id=current_user.id,
        action="update_status",
        resource_type="scheduled_task",
        resource_id=task_id,
        old_data={"status": old_status},
        new_data={"status": status},
    )
    db.add(log)
    db.commit()
    
    return ApiResponse(data=jsonable_encoder(task))


@router.delete("/{task_id}")
def delete_scheduled_task(
    task_id: int,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    """删除周期任务"""
    if not authorization:
        raise HTTPException(status_code=401, detail="not authenticated")
    
    token = authorization.replace("Bearer ", "")
    current_user = get_current_user(db, token)
    
    if not current_user or not check_permission(current_user, "plan", "update"):
        raise HTTPException(status_code=403, detail="permission denied")
    
    task = db.query(ScheduledTask).filter(ScheduledTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="task not found")
    
    db.delete(task)
    db.commit()
    
    # 记录审计日志
    log = AuditLog(
        user_id=current_user.id,
        action="delete",
        resource_type="scheduled_task",
        resource_id=task_id,
        old_data={"name": task.name},
    )
    db.add(log)
    db.commit()
    
    return ApiResponse(data={"deleted": True})
