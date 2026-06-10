from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models.setting import Setting
from ..schemas.setting import SettingCreate, SettingMasked, SettingResponse

router = APIRouter(prefix="/settings", tags=["settings"])

LLM_PROVIDERS = {
    "openai": {
        "label": "OpenAI",
        "models": ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"],
    },
    "anthropic": {
        "label": "Anthropic Claude",
        "models": ["claude-opus-4-8", "claude-sonnet-4-6", "claude-haiku-4-5-20251001"],
    },
    "groq": {
        "label": "Groq (Free)",
        "models": ["llama3-8b-8192", "llama3-70b-8192", "mixtral-8x7b-32768"],
    },
    "ollama": {
        "label": "Ollama (Local)",
        "models": ["llama3", "mistral", "gemma", "phi3"],
    },
}


def _mask(value: str) -> str:
    if len(value) <= 8:
        return "****"
    return value[:4] + "****" + value[-4:]


@router.get("/providers")
def get_providers():
    return LLM_PROVIDERS


@router.get("", response_model=List[SettingMasked])
def list_settings(db: Session = Depends(get_db)):
    settings = db.query(Setting).order_by(Setting.created_at.desc()).all()
    result = []
    for s in settings:
        masked = SettingMasked(
            id=s.id,
            key=s.key,
            value=_mask(s.value or ""),
            provider=s.provider,
            model_name=s.model_name,
            label=s.label,
            is_active=s.is_active,
            created_at=s.created_at,
        )
        result.append(masked)
    return result


@router.post("", response_model=SettingMasked)
def upsert_setting(payload: SettingCreate, db: Session = Depends(get_db)):
    existing = db.query(Setting).filter(Setting.key == payload.key).first()
    if existing:
        existing.value = payload.value
        existing.provider = payload.provider
        existing.model_name = payload.model_name
        existing.label = payload.label
        existing.is_active = payload.is_active
        db.commit()
        db.refresh(existing)
        s = existing
    else:
        s = Setting(**payload.model_dump())
        db.add(s)
        db.commit()
        db.refresh(s)

    return SettingMasked(
        id=s.id,
        key=s.key,
        value=_mask(s.value or ""),
        provider=s.provider,
        model_name=s.model_name,
        label=s.label,
        is_active=s.is_active,
        created_at=s.created_at,
    )


@router.get("/{key}/value", response_model=SettingResponse)
def get_setting_value(key: str, db: Session = Depends(get_db)):
    """Internal endpoint — returns unmasked value for use by AI services."""
    s = db.query(Setting).filter(Setting.key == key).first()
    if not s:
        raise HTTPException(status_code=404, detail="Setting not found")
    return s


@router.delete("/{key}")
def delete_setting(key: str, db: Session = Depends(get_db)):
    s = db.query(Setting).filter(Setting.key == key).first()
    if not s:
        raise HTTPException(status_code=404, detail="Setting not found")
    db.delete(s)
    db.commit()
    return {"message": f"Setting '{key}' deleted."}
