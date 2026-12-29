from sqlalchemy.orm import Session
from fastapi import Depends
from app.database import get_db
from app.models.lab import Lab
from app.schemas.lab import LabResponse, LabCreateRequest, LabUpdateRequest
from app.common.exceptinos import BusinessException
from app.common.response import PageResponse
from operator import or_
from sqlalchemy import select, func


def get_lab_info(current_lab: Lab) -> LabResponse:
    """传入lab的orm对象，返回Pydantic数据类型"""
    return LabResponse.model_validate(current_lab)


def get_lab_page_list(
    db: Session,
    page: int,
    page_size: int,
    keywords: str | None = None,
    status: int | None = None,
):
    """分页查询得到实验室列表"""
    # select * from lab where labname like '%物理实验室%'
    stmt = select(Lab)
    if keywords and keywords.strip():
        # or_用来连接多个查询字段，ilike表示不区分大小写
        # or_(Lab.labname.ilike(f"%{keywords}%"), Lab.name.ilike(f"%{keywords}%"))
        stmt = stmt.where(Lab.name.like(f"%{keywords}%"))
    if status:
        stmt = stmt.where(Lab.status == status)
    # 一共查询到了多少条数据
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = db.execute(count_stmt).scalar_one()
    # 查询实验室列表
    items_stmt = (
        stmt.order_by(Lab.id.desc()).offset((page - 1) * page_size).limit(page_size)
    )
    items = db.execute(items_stmt).scalars().all()
    return PageResponse(
        # 因为继承了BaseModel类，所以构建实例的时候需要使用关键字传参不能使用位置传参
        list=[LabResponse.model_validate(item) for item in items],
        total=total,
    )


def get_lab(lab_id: int, db: Session):
    """获取某一个实验室的详细信息"""
    stmt = select(Lab).where(Lab.id == lab_id)
    lab_info = db.execute(stmt).scalar_one_or_none()
    if not lab_info:
        raise BusinessException(message="该实验室不存在")
    return LabResponse.model_validate(lab_info)


def create_lab(db: Session, data: LabCreateRequest):
    """创建一个新的实验室对象"""
    if db.execute(select(Lab).where(Lab.name == data.name)).scalar_one_or_none():
        raise BusinessException(message="该实验室已存在")
    lab_dict = data.model_dump()
    # 创建一个新的数据库ORM对象
    # **可以把字典解包成关键字参数的形式
    new_lab = Lab(**lab_dict)
    db.add(new_lab)
    db.commit()
    db.refresh(new_lab)
    return LabResponse.model_validate(new_lab)


def update_lab(db: Session, lab_id: int, data: LabCreateRequest):
    """修改已存在实验室的信息"""
    exist_lab = db.execute(select(Lab).where(Lab.id == lab_id)).scalar_one_or_none()
    if not exist_lab:
        raise BusinessException(message="该实验室不存在")
    if data.name is not None:
        duplicate = db.execute(
            select(Lab).where(Lab.name == data.name, Lab.id != lab_id)
        ).scalar_one_or_none()
    if duplicate:
        raise BusinessException(message="该实验室已存在")
    # 为什么需要排除空字段?data中的某些字段可能是空的,如果不把其中的空字段排除掉,那么就会覆盖掉原有的信息
    payload = data.model_dump(exclude_none=True)
    for field, value in payload.items():
        setattr(exist_lab, field, value)
    db.commit()
    db.refresh(exist_lab)
    return LabResponse.model_validate(exist_lab)


def delete_lab(db: Session, lab_id: int):
    """删除已存在的实验室"""
    exist_lab = db.execute(select(Lab).where(Lab.id == lab_id)).scalar_one_or_none()
    if not exist_lab:
        raise BusinessException(message="该实验室信息不存在")
    db.delete(exist_lab)
    db.commit()
