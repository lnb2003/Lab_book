from app.database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer


class Lab(Base):
    __tablename__ = "labs"
    __table_args__ = {"comment": "实验室信息"}

    # Mapped里面的类型是Python类型
    name: Mapped[str] = mapped_column(String(64), comment="实验室的名称", unique=True)
    location: Mapped[str] = mapped_column(String(100), comment="位置", nullable=True)
    description: Mapped[str] = mapped_column(String(500), comment="简介", nullable=True)
    img: Mapped[str] = mapped_column(String(100), comment="封面", nullable=True)
    capacity: Mapped[int] = mapped_column(
        Integer, comment="容量", default=0, nullable=True
    )
    open_time: Mapped[str] = mapped_column(
        String(20), comment="实验室开放时间", nullable=True
    )
    close_time: Mapped[str] = mapped_column(
        String(20), comment="实验室结束时间", nullable=True
    )
    status: Mapped[int] = mapped_column(
        Integer, comment="实验室状态：0-关闭，1-开放", default=1
    )
