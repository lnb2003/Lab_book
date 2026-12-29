from datetime import datetime

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from sqlalchemy import create_engine, DateTime
from app.config import settings

# engine是提供给sessionmaker使用
engine = create_engine(settings.DATABASE_URL)

# 数据库session会话的连接工厂
# 需要调用SessionLocal()才会创建一个新的会话
SessionLocal = sessionmaker(bind=engine, autoflush=False)


# FastAPI中的依赖生成器
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# 定义所有数据库中表的基类
class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(
        primary_key=True, autoincrement=True, comment="主键ID", sort_order=-1
    )
    create_time: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, comment="创建时间"
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间"
    )
