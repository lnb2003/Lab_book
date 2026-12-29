from fastapi import APIRouter, Depends
from app.schemas.user import (
    UserUpdateRequest,
    PasswordUpdateRequest,
    UserCreateRequest,
)
from sqlalchemy.orm import Session
from app.models.user import User
from app.dependencies.auth import get_current_user, get_current_admin
from app.service import user_service
from app.common.response import Response
from app.database import get_db

router = APIRouter(prefix="/user", tags=["用户信息"])


@router.get("/me")
def get_user_info(current_user: User = Depends(get_current_user)):
    """获取当前登录用户信息的接口(User -> UserResponse)"""
    result = user_service.get_user_info(current_user)
    return Response.success(data=result)


@router.put("/me")
def update_user_info(
    data: UserUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """更新当前用户信息的接口"""
    result = user_service.update_user_info(db, current_user, data)
    return Response.success(data=result)


@router.put("/password")
def update_password(
    data: PasswordUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """修改当前用户密码的接口"""
    user_service.update_password(db, current_user, data)
    return Response.success()


@router.get("/list")
def get_user_list(
    page: int = 1,
    page_size: int = 10,
    keywords: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    """current_user只是用来鉴权(管理员)，没有使用"""
    result = user_service.get_user_page_list(db, page, page_size, keywords)
    return Response.success(data=result)


@router.post("")
def create_user(
    data: UserCreateRequest,
    current_user=Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """管理员创建新用户的接口"""
    result = user_service.create_user(db, data)
    return Response.success(data=result)


@router.put("/{user_id}")
def update_user(
    user_id: int,
    data: UserUpdateRequest,
    current_user=Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """管理员更新用户信息"""
    result = user_service.update_user(db, user_id, data)
    return Response.success(data=result)


@router.delete("/{user_id}")
def delete_user(
    user_id: int, current_user=Depends(get_current_admin), db: Session = Depends(get_db)
):
    """管理员删除用户"""
    user_service.delete_user(db, user_id, current_user)
    return Response.success()
