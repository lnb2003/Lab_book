from pydantic import BaseModel


# 上传图片接口返回响应中data的数据类型约束
class fileResponse(BaseModel):
    original_name: str
    disk_name: str
    size: int
    url: str
