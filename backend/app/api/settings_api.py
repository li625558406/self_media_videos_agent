from fastapi import APIRouter
from app.settings import settings
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/api/settings", tags=["settings"])


class SettingsPayload(BaseModel):
    openai_api_key: Optional[str] = None
    claude_api_key: Optional[str] = None
    ollama_base_url: Optional[str] = None
    llm_engine: Optional[str] = None
    tts_engine: Optional[str] = None


@router.get("")
def get_settings():
    return {
        "openai_api_key": mask_key(settings.openai_api_key),
        "claude_api_key": mask_key(settings.claude_api_key),
        "ollama_base_url": settings.ollama_base_url,
        "llm_engine": settings.llm_engine,
        "tts_engine": settings.tts_engine,
    }


def _is_masked(val: Optional[str]) -> bool:
    """Detect if a value is a masked key (contains ****)."""
    return val is not None and "****" in val


@router.put("")
def update_settings(body: SettingsPayload):
    if body.openai_api_key and not _is_masked(body.openai_api_key):
        settings.openai_api_key = body.openai_api_key
    if body.claude_api_key and not _is_masked(body.claude_api_key):
        settings.claude_api_key = body.claude_api_key
    if body.ollama_base_url:
        settings.ollama_base_url = body.ollama_base_url
    if body.llm_engine:
        settings.llm_engine = body.llm_engine
    if body.tts_engine:
        settings.tts_engine = body.tts_engine
    settings.save()
    return {"ok": True}


def mask_key(key: Optional[str]) -> Optional[str]:
    if not key:
        return None
    if len(key) <= 8:
        return "****"
    return key[:4] + "****" + key[-4:]
