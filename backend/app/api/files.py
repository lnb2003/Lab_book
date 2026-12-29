import uuid
import os
import time
import shutil
from fastapi import APIRouter, File, UploadFile
from app.common.exceptinos import BusinessException
from pathlib import Path
from app.config import ALLOWED_EXTENSION, MAX_FILE_SIZE, UPLOAD_DIR
from app.common.response import Response
from app.schemas.files import fileResponse

router = APIRouter(prefix="/files", tags=["文件管理"])


@router.post("/upload")
def upload(file: UploadFile = File(...)):
    """文件上传的接口 接收 multipart/form-data 上传的文件，不是 JSON 请求体"""
    if not file.filename:
        raise BusinessException(message="文件名称不能为空")
    # 获取原始的文件名(eg:用户头像.jpg)
    original_name = os.path.basename(file.filename)
    # 获取文件后缀
    ext = Path(original_name).suffix.lower()
    # 检查文件格式是否在白名单中
    if ext not in ALLOWED_EXTENSION:
        raise BusinessException(message=f"不支持的文件后缀：{ext}")
    # 文件大小校验
    if file.size and file.size > MAX_FILE_SIZE:
        raise BusinessException(
            message=f"文件不能超过{MAX_FILE_SIZE // 1024 // 1024}MB"
        )
    # 设置唯一的文件名称_时间戳(存储在磁盘中)
    # hex可以将uuid转换成32位的字符串并且去掉中间的'-'
    disk_name = f"{int(time.time() * 1000)}_{uuid.uuid4().hex[:8]}{ext}"
    save_path = UPLOAD_DIR / disk_name  #'/'会被重载，save_path仍然是Path对象
    # 通过流式方式写入文件
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    return Response.success(
        data=fileResponse(
            original_name=original_name,
            disk_name=disk_name,
            size=file.size,
            url=f"/uploads/{disk_name}",  # url是给前端访问的静态资源地址，通常还需要后端挂载静态目录
        )
    )
