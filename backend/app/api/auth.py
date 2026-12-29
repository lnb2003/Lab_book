from fastapi import APIRouter, Depends
from app.schemas.auth import LoginRequest, RegisterRequest
from sqlalchemy.orm import Session
from app.database import get_db
from app.common.response import Response
from app.service import auth_service

router = APIRouter(prefix="/auth", tags=["权限验证"])


@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    # 使用service中导入的登录接口，并接收登录成功返回的data
    result = auth_service.login(data, db)
    return Response.success(message="登录成功", data=result)


@router.post("/register")
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    # 使用service中导入的注册接口
    auth_service.register(data, db)
    return Response.success(
        message="注册成功",
    )
