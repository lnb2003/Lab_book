from pydantic import BaseModel, ConfigDict


# 查询实验室信息返回的数据格式
class LabResponse(BaseModel):
    id: int
    name: str
    location: str | None = None
    description: str | None = None
    img: str | None = None
    capacity: int
    open_time: str | None = None
    close_time: str | None = None
    status: int
    # 允许这个shcema从ORM对象身上提取字段构成pydantic对象
    model_config = ConfigDict(from_attributes=True)


# 创建新增实验室发送请求的数据格式
class LabCreateRequest(BaseModel):
    name: str
    location: str | None = None
    description: str | None = None
    img: str | None = None
    capacity: int = 0
    open_time: str | None = None
    close_time: str | None = None
    status: int = 1


# 修改实验室信息发送请求的数据格式(管理员修改)
class LabUpdateRequest(BaseModel):
    name: str | None = None
    location: str | None = None
    description: str | None = None
    img: str | None = None
    capacity: int | None = None
    open_time: str | None = None
    close_time: str | None = None
    status: int | None = None
