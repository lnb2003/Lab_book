from pydantic import BaseModel, ConfigDict


class EquipmentResponse(BaseModel):
    id: int
    lab_id: int
    lab_name: str | None = None
    name: str
    description: str | None = None
    img: str | None = None
    spec: str | None = None  # 型号规格
    quantity: int
    status: int
    model_config = ConfigDict(from_attributes=True)


class EquipmentCreateRequest(BaseModel):
    lab_id: int
    name: str
    description: str | None = None
    img: str | None = None
    spec: str | None = None
    quantity: int
    status: int


class EquipmentUpdateRequest(BaseModel):
    lab_id: int | None
    name: str | None
    description: str | None
    img: str | None
    spec: str | None
    quantity: int | None
    status: int | None
