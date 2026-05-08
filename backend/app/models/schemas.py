from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ProjectCreate(BaseModel):
    title: str = ""
    douyin_url: Optional[str] = None


class ProjectResponse(BaseModel):
    id: str
    title: str
    douyin_url: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProjectDetail(BaseModel):
    id: str
    title: str
    douyin_url: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime
    videos: list = []
    transcript: Optional[dict] = None
    subtitle_config: Optional[dict] = None
    cover_config: Optional[dict] = None
    engine_config: Optional[dict] = None

    model_config = {"from_attributes": True}


class TranscriptUpdate(BaseModel):
    edited_text: str


class EngineConfigUpdate(BaseModel):
    asr_engine: Optional[str] = None
    llm_engine: Optional[str] = None
    tts_engine: Optional[str] = None
    lipsync_engine: Optional[str] = None


class SubtitleConfigUpdate(BaseModel):
    enabled: Optional[bool] = None
    font_size: Optional[int] = None
    position: Optional[str] = None
    color: Optional[str] = None
    stroke_color: Optional[str] = None


class CoverConfigUpdate(BaseModel):
    mode: Optional[str] = None
    title_text: Optional[str] = None
    template_id: Optional[str] = None


class SettingsUpdate(BaseModel):
    openai_api_key: Optional[str] = None
    claude_api_key: Optional[str] = None
    ollama_base_url: Optional[str] = None
    llm_engine: Optional[str] = None
    tts_engine: Optional[str] = None
