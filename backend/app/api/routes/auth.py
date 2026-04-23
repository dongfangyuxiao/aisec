"""
认证路由
用户登录、注册、信息获取
"""
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, Header
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.core.auth import (
    authenticate_user, create_access_token, get_current_user,
    get_password_hash, check_permission
)
from app.models.entities import User, AuditLog
from app.schemas.common import ApiResponse

router = APIRouter(tags=["auth"])


@router.post("/auth/login")
def login(username: str, password: str, db: Session = Depends(get_db)):
    """用户登录"""
    user = authenticate_user(db, username, password)
    if not user:
        raise HTTPException(status_code=401, detail="invalid credentials")
    
    if user.status != "active":
        raise HTTPException(status_code=403, detail="account disabled")
    
    # 更新最后登录时间
    user.last_login = datetime.now(UTC)
    db.commit()
    
    # 创建访问令牌
    access_token = create_access_token(data={"sub": user.username})
    
    # 记录审计日志
    log = AuditLog(
        user_id=user.id,
        action="login",
        resource_type="user",
        resource_id=user.id,
        new_data={"username": username},
    )
    db.add(log)
    db.commit()
    
    return ApiResponse(data={
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
        }
    })


@router.get("/auth/me")
def get_me(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """获取当前用户信息"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="not authenticated")
    
    token = authorization.replace("Bearer ", "")
    user = get_current_user(db, token)
    
    if not user:
        raise HTTPException(status_code=401, detail="invalid token")
    
    return ApiResponse(data={
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "status": user.status,
        "last_login": user.last_login,
    })


@router.get("/users")
def list_users(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
    page: int = 1,
    page_size: int = 20,
):
    """获取用户列表（仅管理员）"""
    if not authorization:
        raise HTTPException(status_code=401, detail="not authenticated")
    
    token = authorization.replace("Bearer ", "")
    current_user = get_current_user(db, token)
    
    if not current_user or not check_permission(current_user, "user", "view"):
        raise HTTPException(status_code=403, detail="permission denied")
    
    from sqlalchemy import func
    total = db.query(User).count()
    offset = (page - 1) * page_size
    items = db.query(User).order_by(User.id.desc()).offset(offset).limit(page_size).all()
    
    return ApiResponse(data={
        "items": jsonable_encoder(items),
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "pages": (total + page_size - 1) // page_size
        }
    })
