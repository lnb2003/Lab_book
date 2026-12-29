from pydantic import BaseModel, ConfigDict


# 查询用户信息返回的数据格式
class UserResponse(BaseModel):
    id: int
    username: str
    name: str
    role: str
    email: str | None = None
    phone: str | None = None
    avatar: str | None = None
    status: int
    # 允许这个shcema从ORM对象身上提取字段构成pydantic对象
    model_config = ConfigDict(from_attributes=True)


# 创建新增用户发送请求的数据格式
class UserCreateRequest(BaseModel):
    username: str
    password: str = "123456"
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    avatar: str | None = None
    role: str = "student"
    status: int | None = 1


# 修改用户信息发送请求的数据格式(包括用户自己修改和管理员修改)
class UserUpdateRequest(BaseModel):
    username: str
    password: str | None
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    avatar: str | None = None
    role: str | None = None
    status: int | None = None


# 用户修改密码发送请求的数据格式
class PasswordUpdateRequest(BaseModel):
    old_password: str
    new_password: str
