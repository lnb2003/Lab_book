from fastapi import APIRouter, Depends
from app.schemas.reservation import AuditReservationRequest, ReservationCreateRequest
from app.models.user import User
from sqlalchemy.orm import Session
from app.dependencies.auth import get_current_admin, get_current_user
from app.service import reservation_service
from app.common.response import Response
from app.database import get_db

router = APIRouter(prefix="/reservation", tags=["实验室预约相关的接口"])


@router.get("/list")
def get_reservation_page_list(
    page: int = 1,
    page_size: int = 10,
    status: int | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取预约记录列表的接口"""
    result = reservation_service.get_reservation_page_list(
        db, current_user, page, page_size, status
    )
    return Response.success(data=result)


@router.post("")
def create_reservation(
    data: ReservationCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """创建预约的接口"""
    reservation_service.create_reservation(db, current_user, data)
    return Response.success()


@router.put("/{reservation_id}/cancel")
def cancel_reservation(
    reservation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """学生删除预约记录的接口
    因为是修改预约单的状态所以使用put类型的请求
    """
    reservation_service.cancel_reservation(db, current_user, reservation_id)
    return Response.success()


@router.put("/{reservation_id}/audit")
def audit_reservation(
    reservation_id: int,
    data: AuditReservationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    """管理员审核待审核的预约的接口"""
    reservation_service.audit_reservation(db, reservation_id, data.status)
    return Response.success()
