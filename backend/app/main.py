import asyncio
from contextlib import asynccontextmanager
import traceback
from fastapi import FastAPI, HTTPException

from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from app.models import user
from app.models import lab
from app.models import equi
from app.models import reservation
from app.database import Base, engine
from app.api import api
from starlette.middleware.cors import CORSMiddleware
from app.service import reservation_service
from app.service import kb_service
from app.common.exceptinos import (
    BusinessException,
    business_exception_handler,
    http_exception_handler,
    validation_exception_handler,
    global_exception_handler,
)
from app.config import UPLOAD_DIR

# 自动创建数据库和数据库中的表
Base.metadata.create_all(bind=engine)
origins = ["http://localhost:5173", "http://127.0.0.1:5173"]


@asynccontextmanager
async def lifescan(app: FastAPI):
    try:
        await asyncio.to_thread(kb_service.warmup)
    except Exception as e:
        traceback.print_exc()
    # 启动项目开启异步的扫描任务
    task = asyncio.create_task(reservation_service.run_expire_scan())
    try:
        yield
    finally:
        task.cancel()  # 关闭项目同时取消异步任务
        await asyncio.gather(
            task, return_exceptions=True
        )  # 取消任务不再把CancelError抛给lifeSpan


app = FastAPI(lifespan=lifescan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # 允许的前端源
    allow_credentials=True,  # 允许前端携带Authorization token
    allow_methods=["*"],  # 允许所有请求方法：GET POST PUSH DELETE OPTIONS
    allow_headers=["*"],  # 允许所有请求头 包含Authorization
)
app.include_router(api)
# 注册自定义异常处理器
app.add_exception_handler(BusinessException, business_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
# 全局的异常兜底，必须放在最后注册
app.add_exception_handler(Exception, global_exception_handler)
# 挂载静态的文件目录  http://127.0.0.1:8000/uploads/xxx.jpg
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")


@app.get("/")
def root():
    return {"message": "FastAPI工程正在运行中"}
