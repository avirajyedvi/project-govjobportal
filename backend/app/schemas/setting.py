from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID


class SettingCreate(BaseModel):
    key: str
    value: str
    provider: Optional[str] = None
    model_name: Optional[str] = None
    label: Optional[str] = None
    is_active: Optional[bool] = True


class SettingResponse(BaseModel):
    id: UUID
    key: str
    value: str          # masked in list endpoint, full in detail
    provider: Optional[str]
    model_name: Optional[str]
    label: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SettingMasked(BaseModel):
    id: UUID
    key: str
    value: str          # e.g. "sk-...xxxx"
    provider: Optional[str]
    model_name: Optional[str]
    label: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
