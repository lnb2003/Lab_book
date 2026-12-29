from fastapi import APIRouter, Depends
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    RegisterResponse,
)
from app.schemas.user import UserResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.utils.password import vertify_password, hash_password
from app.utils.jwt import create_access_token
from app.common.response import Response
from app.common.exceptinos import BusinessException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError


def login(data: LoginRequest, db: Session = Depends(get_db)):
    # 根据目前用户的账号查询数据库
    user = db.query(User).filter(User.username == data.username).first()
    user = db.execute(
        select(User).where(User.username == data.username)
    ).scalar_one_or_none()
    # 查询账号是否存在以及密码是否正确
    if not user or not vertify_password(data.password, user.password):
        raise BusinessException(message="账号或者密码错误")
    # 验证账号目前的状态
    if user.status != 1:
        raise BusinessException(message="账号已被禁用")
    # 生成登录用户的token
    token = create_access_token(user.id)
    # 返回响应
    return LoginResponse(token=token, user=UserResponse.model_validate(user))


def register(data: RegisterRequest, db: Session = Depends(get_db)):
    # 根据输入的用户名检查数据库中是否已经存在
    user = db.execute(
        select(User).where(User.username == data.username)
    ).scalar_one_or_none()
    if user:
        # 用户名已存在
        raise BusinessException(message="该用户名已存在")
    # 将用户信息写入数据库
    user = User(
        username=data.username,
        password=hash_password(data.password),
        name=data.name or data.username,
        role="student",
        status=1,
    )
    try:
        db.add(user)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise BusinessException(message="该用户名已存在")
    # 从数据库中查询并更新user对象
    db.refresh(user)
