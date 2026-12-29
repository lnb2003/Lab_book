from sqlalchemy.orm import Session
from fastapi import Depends
from app.database import get_db
from app.models.equi import Equipment
from app.schemas.equi import (
    EquipmentResponse,
    EquipmentCreateRequest,
    EquipmentUpdateRequest,
)
from app.common.exceptinos import BusinessException
from app.common.response import PageResponse
from operator import or_
from app.models.lab import Lab
from sqlalchemy import select, func


def get_equiment_info(current_equiment: Equipment) -> EquipmentResponse:
    return EquipmentResponse.model_validate(current_equiment)


def get_equiment_page_list(
    db: Session,
    page: int,
    page_size: int,
    keywords: str | None = None,
    lab_id: int = None,
):
    """分页模糊查询得到实验设备列表"""
    # select * from equiment where equimentname like '%显微镜%'
    stmt = select(Equipment)
    if keywords:
        stmt = stmt.where(Equipment.name.like(f"%{keywords}%"))
    if lab_id:
        stmt = stmt.where(Equipment.lab_id == lab_id)
    # 一共查询到了多少条数据
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = db.execute(count_stmt).scalar_one()
    items = db.execute(stmt).scalars().all()
    result = []
    for item in items:
        # 获取到每一个设备的Pydantic数据类型
        data = EquipmentResponse.model_validate(item)
        # 给Pydantic数据的lab_name属性赋值
        data.lab_name = item.lab.name if item.lab else None
        result.append(data)
    return PageResponse(
        # 因为继承了BaseModel类，所以构建实例的时候需要使用关键字传参不能使用位置传参
        list=result,
        total=total,
    )


def create_equiment(db: Session, data: EquipmentCreateRequest):
    """创建一个新的实验设备对象"""
    if db.execute(
        select(Equipment).where(Equipment.name == data.name)
    ).scalar_one_or_none():
        raise BusinessException(message="该实验室已存在")
    # pydantic对象转换成字典
    equiment_dict = data.model_dump()
    # 创建一个新的数据库ORM对象
    # **可以把字典解包成关键字参数的形式
    new_equiment = Equipment(**equiment_dict)
    db.add(new_equiment)
    db.commit()
    db.refresh(new_equiment)
    # ORM对象 ->EquimentResponse实例（Pydantic）
    # lab_name是Pydantic定义的字段，数据库中的对象是没有这个字段的
    result = EquipmentResponse.model_validate(new_equiment)
    result.lab_name = new_equiment.lab.name if new_equiment.lab else None
    return result


def update_equiment(db: Session, equiment_id: int, data: EquipmentUpdateRequest):
    """修改已存在实验设备的信息"""
    exist_equiment = db.execute(
        select(Equipment).where(Equipment.id == equiment_id)
    ).scalar_one_or_none()
    if not exist_equiment:
        raise BusinessException(message="该实验设备不存在")
    # 为什么需要排除空字段?data中的某些字段可能是空的,如果不把其中的空字段排除掉,那么就会覆盖掉原有的信息
    # Pydantic -> dict
    payload = data.model_dump(exclude_none=True)
    # 拿到该设备所属的实验室id
    lab_id = payload.get("lab_id", None)
    lab = db.execute(select(Lab).where(Lab.id == lab_id)).scalar_one_or_none()
    if not lab:
        raise BusinessException(message="所属实验室名称不存在")
    if data.name is not None:
        # 如果修改了实验设备名称
        duplicate = db.execute(
            select(Equipment).where(
                Equipment.lab_id == data.lab_id,
                Equipment.name == data.name,
                Equipment.id != equiment_id,
            )
        ).scalar_one_or_none()
    if duplicate:
        raise BusinessException(message="同一个实验室中不能存在相同名称的设备")
    for field, value in payload.items():
        setattr(exist_equiment, field, value)
    db.commit()
    db.refresh(exist_equiment)
    result = EquipmentResponse.model_validate(exist_equiment)
    result.lab_name = exist_equiment.lab.name if exist_equiment.lab else None
    return result


def delete_equiment(db: Session, equiment_id: int):
    """删除已存在的实验设备"""
    exist_equiment = db.query(Equipment).filter(Equipment.id == equiment_id).first()
    if not exist_equiment:
        raise BusinessException(message="该实验室信息不存在")
    db.delete(exist_equiment)
    db.commit()
