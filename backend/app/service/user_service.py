from app.schemas.user import UserUpdateRequest
from sqlalchemy.orm import Session
from fastapi import Depends
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserResponse, PasswordUpdateRequest, UserCreateRequest
from app.utils.password import vertify_password, hash_password
from app.common.exceptinos import BusinessException
from app.common.response import PageResponse
from operator import or_
from sqlalchemy import func, select


def get_user_info(current_user: User) -> UserResponse:
    # 将数据库中的User对象转换成UserRespnse的Pydantic类型
    return UserResponse.model_validate(current_user)


def update_user_info(db: Session, current_user: User, data: UserUpdateRequest):
    # 注意：输入数据data中可能存在空属性
    # 将pydantic对象转换成字典
    """当前用户修改自己的账户信息，排除role、status这两个字段，即使前端传递了也不采用"""
    user_dict = data.model_dump(exclude_none=True, exclude={"role", "status"})
    for key, value in user_dict.items():
        # 便利过滤之后的字典，然后写到current_user这个orm实例身上
        setattr(current_user, key, value)
    db.commit()
    db.refresh(current_user)
    return UserResponse.model_validate(current_user)


def update_password(db: Session, current_user: User, data: PasswordUpdateRequest):
    # 验证输入的旧密码是否正确
    if not vertify_password(data.old_password, current_user.password):
        raise BusinessException(message="原密码错误！")
    if data.old_password == data.new_password:
        raise BusinessException(message="新密码不能与原密码相同")
    # 修改数据库orm对象的数据
    current_user.password = hash_password(data.new_password)
    db.commit()


def get_user_page_list(
    db: Session, page: int, page_size: int, keywords: str | None = None
):
    """分页模糊查询得到用户列表"""
    # select * from user where username like '%张%'
    # 先构造初步查询条件
    stmt = select(User)
    if keywords and keywords.strip():
        """
        # or_用来连接多个查询字段，ilike表示不区分大小写
        # or_(User.username.ilike(f"%{keywords}%"), User.name.ilike(f"%{keywords}%"))
        """
        stmt = stmt.where(User.username.like(f"%{keywords}%"))
    # 构造查询总数的sql
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = db.execute(count_stmt).scalar_one()
    items_stmt = (
        stmt.order_by(User.id.desc()).offset((page - 1) * page_size).limit(page_size)
    )
    items = db.execute(items_stmt).scalars().all()
    return PageResponse(
        # 因为继承了BaseModel类，所以构建实例的时候需要使用关键字传参不能使用位置传参
        list=[UserResponse.model_validate(item) for item in items],
        total=total,
    )


def create_user(db: Session, data: UserCreateRequest):
    """管理员创建一个新的用户"""
    if db.query(User).filter(User.username == data.username).first():
        raise BusinessException(message="该用户名已存在")
    # 创建一个新的数据库ORM对象
    new_user = User(
        username=data.username,
        password=hash_password(data.password),
        name=data.name,
        email=data.email,
        phone=data.phone,
        avatar=data.avatar,
        role=data.role,
        status=data.status,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return UserResponse.model_validate(new_user)


def update_user(db: Session, user_id: int, data: UserCreateRequest):
    """管理员修改已存在用户的信息"""
    exist_user = db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
    if not exist_user:
        raise BusinessException(message="该用户信息不存在")
    if data.username is not None:
        duplicate = db.execute(
            select(User).where(User.username == data.username, User.id != user_id)
        ).scalar_one_or_none()
    if duplicate:
        raise BusinessException(message="该用户名已存在")

    # 将Pydantic类型数据转换成字典
    payload = data.model_dump(exclude_none=True)

    for field, value in payload.items():
        if field == "password":
            value = hash_password(value)
            setattr(exist_user, field, value)
        # 所有字段都执行赋值
        setattr(exist_user, field, value)
    db.commit()
    db.refresh(exist_user)
    return UserResponse.model_validate(exist_user)


def delete_user(db: Session, user_id: int, current_user: User):
    """管理员删除已存在用户"""
    if user_id == current_user.id:
        raise BusinessException(message="不能删除当前登录的用户")
    exist_user = db.query(User).filter(User.id == user_id).first()
    if not exist_user:
        raise BusinessException(message="该用户信息不存在")
    db.delete(exist_user)
    db.commit()
