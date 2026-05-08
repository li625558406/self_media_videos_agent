import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Text, Float, Boolean, Integer,
    ForeignKey, DateTime
)
from sqlalchemy.orm import relationship
from app.models.database import Base
import enum


def _uuid():
    return str(uuid.uuid4())


class ProjectStatus(str, enum.Enum):
    draft = "draft"
    extracting = "extracting"
    rewriting = "rewriting"
    waiting_confirm = "waiting_confirm"
    generating = "generating"
    done = "done"
    failed = "failed"


class VideoType(str, enum.Enum):
    source = "source"
    upload = "upload"
    audio = "audio"
    output = "output"


class TranscriptStatus(str, enum.Enum):
    raw = "raw"
    rewritten = "rewritten"
    confirmed = "confirmed"


class Project(Base):
    __tablename__ = "projects"

    id = Column(String, primary_key=True, default=_uuid)
    title = Column(String, default="")
    douyin_url = Column(String, nullable=True)
    status = Column(String, default=ProjectStatus.draft.value)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    videos = relationship("ProjectVideo", back_populates="project", cascade="all, delete-orphan")
    transcript = relationship("Transcript", back_populates="project", uselist=False, cascade="all, delete-orphan")
    subtitle_config = relationship("SubtitleConfig", back_populates="project", uselist=False, cascade="all, delete-orphan")
    cover_config = relationship("CoverConfig", back_populates="project", uselist=False, cascade="all, delete-orphan")
    engine_config = relationship("EngineConfig", back_populates="project", uselist=False, cascade="all, delete-orphan")


class ProjectVideo(Base):
    __tablename__ = "project_videos"

    id = Column(String, primary_key=True, default=_uuid)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    video_type = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    duration = Column(Float, default=0.0)
    status = Column(String, default="done")

    project = relationship("Project", back_populates="videos")


class Transcript(Base):
    __tablename__ = "transcripts"

    id = Column(String, primary_key=True, default=_uuid)
    project_id = Column(String, ForeignKey("projects.id"), unique=True)
    original_text = Column(Text, default="")
    rewritten_text = Column(Text, default="")
    edited_text = Column(Text, default="")
    status = Column(String, default=TranscriptStatus.raw.value)

    project = relationship("Project", back_populates="transcript")


class SubtitleConfig(Base):
    __tablename__ = "subtitle_configs"

    id = Column(String, primary_key=True, default=_uuid)
    project_id = Column(String, ForeignKey("projects.id"), unique=True)
    enabled = Column(Boolean, default=True)
    font_size = Column(Integer, default=28)
    position = Column(String, default="bottom")
    color = Column(String, default="#FFFFFF")
    stroke_color = Column(String, default="#000000")

    project = relationship("Project", back_populates="subtitle_config")


class CoverConfig(Base):
    __tablename__ = "cover_configs"

    id = Column(String, primary_key=True, default=_uuid)
    project_id = Column(String, ForeignKey("projects.id"), unique=True)
    mode = Column(String, default="template")
    title_text = Column(String, default="")
    template_id = Column(String, default="default")

    project = relationship("Project", back_populates="cover_config")


class EngineConfig(Base):
    __tablename__ = "engine_configs"

    id = Column(String, primary_key=True, default=_uuid)
    project_id = Column(String, ForeignKey("projects.id"), unique=True)
    asr_engine = Column(String, default="whisper")
    llm_engine = Column(String, default="openai")
    tts_engine = Column(String, default="edge")
    lipsync_engine = Column(String, default="wav2lip")

    project = relationship("Project", back_populates="engine_config")
