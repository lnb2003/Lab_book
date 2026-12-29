from fastapi import APIRouter, Depends
from app.schemas.equi import (
    EquipmentUpdateRequest,
    EquipmentCreateRequest,
)
from sqlalchemy.orm import Session
from app.dependencies.auth import get_current_admin
from app.service import equi_service
from app.common.response import Response
from app.database import get_db

router = APIRouter(prefix="/equi", tags=["实验设备相关的接口"])


@router.get("/list")
def get_equiment_list(
    page: int = 1,
    page_size: int = 10,
    keywords: str | None = None,
    db: Session = Depends(get_db),
    lab_id: int | None = None,
):
    """获取全部实验设备的列表"""
    result = equi_service.get_equiment_page_list(db, page, page_size, keywords, lab_id)
    return Response.success(data=result)


@router.post("")
def create_equiment(
    data: EquipmentCreateRequest,
    current_user=Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """添加实验设备"""
    result = equi_service.create_equiment(db, data)
    return Response.success(data=result)


@router.put("/{equiment_id}")
def update_equiment(
    equiment_id: int,
    data: EquipmentUpdateRequest,
    current_user=Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """更新实验设备信息"""

    result = equi_service.update_equiment(db, equiment_id, data)
    return Response.success(data=result)


@router.delete("/{equiment_id}")
def delete_equiment(
    equiment_id: int,
    current_user=Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """删除实验设备"""
    equi_service.delete_equiment(db, equiment_id)
    return Response.success()
