from pydantic import BaseModel


class UserConfigResponse(BaseModel):
    key: str
    value: str
    updated_at: str

    model_config = {"from_attributes": True}


class UserConfigUpdate(BaseModel):
    key: str
    value: str
