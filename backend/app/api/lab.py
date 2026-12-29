from fastapi import APIRouter, Depends
from app.schemas.lab import (
    LabUpdateRequest,
    LabCreateRequest,
)
from sqlalchemy.orm import Session
from app.dependencies.auth import get_current_admin, get_current_user
from app.service import lab_service
from app.common.response import Response
from app.database import get_db

router = APIRouter(prefix="/lab", tags=["实验室相关的接口"])


@router.get("/list")
def get_lab_list(
    page: int = 1,
    page_size: int = 10,
    keywords: str | None = None,
    status: int | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """获取全部实验室的列表"""
    result = lab_service.get_lab_page_list(db, page, page_size, keywords, status)
    return Response.success(data=result)


@router.get("/{lab_id}")
def get_lab(
    lab_id: int, current_user=Depends(get_current_user), db: Session = Depends(get_db)
):
    """根据实验室的ID获取该实验室的详细信息"""
    result = lab_service.get_lab(lab_id, db)
    return Response.success(data=result)


@router.post("")
def create_lab(
    data: LabCreateRequest,
    current_user=Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """添加实验室"""
    result = lab_service.create_lab(db, data)
    return Response.success(data=result)


@router.put("/{lab_id}")
def update_lab(
    lab_id: int,
    data: LabUpdateRequest,
    current_user=Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """更新实验室信息"""
    result = lab_service.update_lab(db, lab_id, data)
    return Response.success(data=result)


@router.delete("/{lab_id}")
def delete_lab(
    lab_id: int, current_user=Depends(get_current_admin), db: Session = Depends(get_db)
):
    lab_service.delete_lab(db, lab_id)
    return Response.success()
