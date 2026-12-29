from app.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, ForeignKey
from app.models.lab import Lab


class Equipment(Base):
    __tablename__ = "equipments"
    __table_args__ = {"comment": "实验室设备信息"}

    # Mapped里面的类型是Python类型 注意这里的labs是表名
    lab_id: Mapped[int] = mapped_column(
        ForeignKey("labs.id"), comment="所属实验室", nullable=False
    )
    name: Mapped[str] = mapped_column(String(64), comment="设备名称", nullable=False)
    description: Mapped[str | None] = mapped_column(
        String(500), comment="简介", nullable=True
    )
    img: Mapped[str | None] = mapped_column(String(200), comment="图片")
    spec: Mapped[str | None] = mapped_column(String(100), comment="型号规格")
    quantity: Mapped[int] = mapped_column(Integer, comment="数量", default=1)
    status: Mapped[int] = mapped_column(
        Integer, comment="状态：1-正常；0-维修", default=1
    )
    lab: Mapped[Lab] = relationship()
