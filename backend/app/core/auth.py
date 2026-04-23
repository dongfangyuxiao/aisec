"""
认证授权模块
JWT认证和权限控制
"""
from datetime import UTC, datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from app.models.entities import User
from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = settings.secret_key or "your-secret-key-here"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24小时


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """获取密码哈希"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """创建访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_token(token: str) -> Optional[dict]:
    """解码令牌"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    """认证用户"""
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def get_current_user(db: Session, token: str) -> Optional[User]:
    """获取当前用户"""
    payload = decode_token(token)
    if payload is None:
        return None
    username = payload.get("sub")
    if username is None:
        return None
    user = db.query(User).filter(User.username == username).first()
    return user


# 角色权限定义
ROLE_PERMISSIONS = {
    "admin": ["*"],  # 所有权限
    "manager": [
        "project:*",
        "asset:*",
        "plan:*",
        "run:*",
        "finding:*",
        "report:*",
        "user:view",
    ],
    "operator": [
        "project:view",
        "asset:view",
        "plan:view",
        "run:create",
        "finding:view",
        "finding:update",
        "report:view",
    ],
    "viewer": [
        "project:view",
        "asset:view",
        "plan:view",
        "run:view",
        "finding:view",
        "report:view",
    ],
}


def check_permission(user: User, resource: str, action: str) -> bool:
    """检查用户权限"""
    if user.role == "admin":
        return True
    
    permissions = ROLE_PERMISSIONS.get(user.role, [])
    required = f"{resource}:{action}"
    
    for perm in permissions:
        if perm == "*" or perm == required:
            return True
        if perm.endswith(":*") and perm.split(":")[0] == resource:
            return True
    
    return False
