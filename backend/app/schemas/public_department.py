from pydantic import BaseModel, ConfigDict


class PublicDepartment(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: str
    description: str | None
    qr_token: str
