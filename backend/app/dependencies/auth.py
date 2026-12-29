from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException, status
from app.database import get_db
from sqlalchemy.orm import Session
from app.utils.jwt import decode_access_token
from app.models.user import User
from app.common.exceptinos import BusinessException
from sqlalchemy import select

# 从请求头提取token，oauth2_schema是一个依赖对象
oauth2_schema = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


# oauth2_schema实现了__call__()方法，所以也可以通过依赖注入得到返回值
def get_current_user(
    token: str = Depends(oauth2_schema), db: Session = Depends(get_db)
) -> User:
    """JWT token鉴权验证合法性（验证当前普通用户）
    返回的是一个数据库中User的orm对象
    """
    try:
        # payload中有user_id和过期时间
        payload = decode_access_token(token)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="登录已失效，请重新登录"
        )
    # 获取用户id
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的登录凭证"
        )
    # 在数据库中根据用户id查询用户信息
    user = db.query(User).filter(User.id == user_id).first()
    user = db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
    if user.status != 1:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="用户已经被禁用"
        )
    return user


def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    """验证当前用户是否属于admin
    返回待验证的用户
    """
    if current_user.role != "admin":
        raise BusinessException(message="没有权限访问", code=403)
    return current_user
