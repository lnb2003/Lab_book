import asyncio

from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.reservation import ReservationCreateRequest, ReservationResponse
from app.common.exceptinos import BusinessException
from app.common.response import PageResponse
from app.models.lab import Lab
from app.models.equi import Equipment
from app.models.reservation import Reservation
from app.database import SessionLocal
from datetime import datetime
from sqlalchemy import select, func


def create_reservation(db: Session, current_user: User, data: ReservationCreateRequest):
    """创建预约的方法"""
    # 先判断传递过来的数据是否合法
    # 判断预约的开始时间和结束时间是否合法
    if data.end_time < data.start_time:
        raise BusinessException(messgae="预约的结束时间必须晚于开始时间")
    # 判断预约的实验室是否存在
    lab = db.execute(select(Lab).where(Lab.id == data.lab_id)).scalar_one_or_none()
    if not lab:
        raise BusinessException(message="实验室不存在")
    if lab.status != 1:
        raise BusinessException(message="实验室已关闭")
    # 预约时间和当前时间的判断
    now = datetime.now()
    # 获取当前的日期（年-月-日）
    current_date = now.strftime("%Y-%m-%d")
    # 获取当前的时间（时：分）
    current_time = now.strftime("%H:%M")
    if data.date < current_date:
        raise BusinessException(message="预约的日期不能早于当前日期")
    if data.end_time < data.start_time:
        raise BusinessException(message="预约的结束时间必须晚于开始时间")
    if data.date == current_date and data.end_time < current_time:
        raise BusinessException(message="预约的结束时间不能早于当前时间")
    if lab.open_time and data.start_time < lab.open_time:
        raise BusinessException(message="预约时间不能早于实验室的开放时间")
    if lab.close_time and data.end_time > lab.close_time:
        raise BusinessException(message="预约时间不能晚于实验室的关闭时间")

    # 公共的时间冲突条件（两个区间重叠：新开始 < 已有结束 且 新结束 > 已有开始）
    base_conditions = [
        Reservation.lab_id == data.lab_id,
        Reservation.date == data.date,
        Reservation.status == 1,
        Reservation.start_time < data.end_time,
        Reservation.end_time > data.start_time,
    ]

    if data.equipment_id:
        # 预约实验室设备
        equipment = db.execute(
            select(Equipment).where(
                Equipment.id == data.equipment_id,
                Equipment.lab_id == data.lab_id,  # 确认设备属于该实验室
            )
        ).scalar_one_or_none()
        if not equipment:
            raise BusinessException(message="实验室设备不存在")
        if equipment.status != 1:
            raise BusinessException(message="实验室设备正在维修")

        # 判断该设备预约时间段是否被占用
        conflict_stmt = select(Reservation).where(
            *base_conditions,
            Reservation.equipment_id == data.equipment_id,
        )
        if db.scalars(conflict_stmt).first():
            raise BusinessException(message="该设备在该时间段已被预约")

    else:
        # 只预约实验室（不指定设备）
        conflict_stmt = select(Reservation).where(
            *base_conditions,
            # 不指定equipment_id就是不与预约设备的记录冲突
            Reservation.equipment_id.is_(None),
        )
        if db.scalars(conflict_stmt).first():
            raise BusinessException(message="该时间段实验室已被预约")

    add_reservation = Reservation(
        user_id=current_user.id,
        lab_id=data.lab_id,
        equipment_id=data.equipment_id,
        date=data.date,
        start_time=data.start_time,
        end_time=data.end_time,
        remark=data.remark,
        status=0,
    )

    db.add(add_reservation)
    db.commit()


def get_reservation_page_list(
    db: Session, current_user: User, page: int, page_size: int, status: int | None
):
    """分页查询预约的记录"""
    # 定义查询的对象
    stmt = select(Reservation)
    if current_user.role == "student":
        # 学生只能查询自己的预约记录
        stmt = stmt.where(Reservation.user_id == current_user.id)
    if status is not None:
        stmt = stmt.where(Reservation.status == status)
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = db.execute(count_stmt).scalar_one()
    items_stmt = (
        stmt.order_by(Lab.id.desc()).offset((page - 1) * page_size).limit(page_size)
    )
    items = db.execute(stmt).scalars().all()
    results = []
    for item in items:
        # item是orm对象
        result = ReservationResponse.model_validate(item)  # result是Pydantic数据
        # 修改三个属性字段
        result.user_name = item.user.username
        result.lab_name = item.lab.name
        result.equipment_name = item.equipment.name if item.equipment else None
        result.type = "设备" if item.equipment_id else "实验室"
        results.append(result)

    return PageResponse(list=results, total=total)


def cancel_reservation(db: Session, current_user: User, reservation_id: int):
    """学生取消创建的预约的接口"""

    exist_reservation = db.execute(
        select(Reservation).where(Reservation.id == reservation_id)
    ).scalar_one_or_none()
    if not exist_reservation:
        raise BusinessException(message="该预约记录不存在！")
    if exist_reservation.user_id != current_user.id:
        raise BusinessException(message="无权限删除非本人的预约", code=403)
    if exist_reservation.status != 0:
        raise BusinessException(message="当前状态无法取消")
    # 成功取消就修改预约单状态
    exist_reservation.status = 3
    db.commit()


def audit_reservation(db: Session, reservation_id: int, status: int):
    """管理员审核预约
    传入的参数status是审核的结果
    """
    if status not in [1, 2]:
        raise BusinessException(message="审核状态错误")
    exist_reservation = db.execute(
        select(Reservation).where(Reservation.id == reservation_id)
    ).scalar_one_or_none()
    if not exist_reservation:
        raise BusinessException(message="该预约记录不存在！")
    if exist_reservation.status != 0:
        raise BusinessException(message="当前状态无法审核！")
    # 成功修改预约状态
    exist_reservation.status = status
    db.commit()


def expire_pending_reservations():
    """取消超时的待审核预约单
    因为该函数不在 HTTP 请求中，拿不到 Depends(get_db)，需要自己开一个会话；try/finally 负责用完关闭，防止连接泄漏。
    """
    db = SessionLocal()
    try:
        now_time = datetime.now()
        # 转换时间格式
        today = now_time.strftime("%Y-%m-%d")
        time = now_time.strftime("%H:%M")
        # 拿到所有的待审核预约单
        items = db.query(Reservation).filter(Reservation.status == 0).all()
        # 记录是否需要存在过期的预约（flag）
        changed = False
        for item in items:
            # 今天之前的预约
            if item.date < today:
                item.status = 3
                changed = True
            # 今天的预约结束时间在当前时间之前
            elif item.date == today:
                if item.end_time < time:
                    item.status = 3
                    changed = True
        if changed == True:
            # 如果存在需要清理的预约单就提交数据库
            db.commit()
    finally:
        db.close()


import logging

logger = logging.getLogger(__name__)


async def run_expire_scan():
    try:
        while True:
            await asyncio.to_thread(expire_pending_reservations)
            await asyncio.sleep(60)
    except asyncio.CancelledError:
        return
