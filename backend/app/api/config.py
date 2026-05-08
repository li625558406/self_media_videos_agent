from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.tables import EngineConfig, SubtitleConfig, CoverConfig, Project
from app.models.schemas import EngineConfigUpdate, SubtitleConfigUpdate, CoverConfigUpdate
from fastapi import HTTPException

router = APIRouter(prefix="/api/projects/{project_id}/config", tags=["config"])


def _ensure_project_exists(db: Session, project_id: str):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")


_ENGINE_DEFAULTS = {"asr_engine": "whisper", "llm_engine": "openai", "tts_engine": "edge", "lipsync_engine": "wav2lip"}
_SUBTITLE_DEFAULTS = {"enabled": True, "font_size": 28, "position": "bottom", "color": "#FFFFFF", "stroke_color": "#000000"}
_COVER_DEFAULTS = {"mode": "template", "title_text": "", "template_id": "default"}

# --- Engine Config ---

@router.get("/engine")
def get_engine_config(project_id: str, db: Session = Depends(get_db)):
    _ensure_project_exists(db, project_id)
    cfg = db.query(EngineConfig).filter(EngineConfig.project_id == project_id).first()
    if not cfg:
        return _ENGINE_DEFAULTS
    return cfg


@router.put("/engine")
def update_engine_config(project_id: str, body: EngineConfigUpdate, db: Session = Depends(get_db)):
    _ensure_project_exists(db, project_id)
    cfg = db.query(EngineConfig).filter(EngineConfig.project_id == project_id).first()
    if not cfg:
        cfg = EngineConfig(project_id=project_id)
        db.add(cfg)
    for key, val in body.model_dump(exclude_none=True).items():
        setattr(cfg, key, val)
    db.commit()
    return {"ok": True}


# --- Subtitle Config ---

@router.get("/subtitle")
def get_subtitle_config(project_id: str, db: Session = Depends(get_db)):
    _ensure_project_exists(db, project_id)
    cfg = db.query(SubtitleConfig).filter(SubtitleConfig.project_id == project_id).first()
    if not cfg:
        return _SUBTITLE_DEFAULTS
    return cfg


@router.put("/subtitle")
def update_subtitle_config(project_id: str, body: SubtitleConfigUpdate, db: Session = Depends(get_db)):
    _ensure_project_exists(db, project_id)
    cfg = db.query(SubtitleConfig).filter(SubtitleConfig.project_id == project_id).first()
    if not cfg:
        cfg = SubtitleConfig(project_id=project_id)
        db.add(cfg)
    for key, val in body.model_dump(exclude_none=True).items():
        setattr(cfg, key, val)
    db.commit()
    return {"ok": True}


# --- Cover Config ---

@router.get("/cover")
def get_cover_config(project_id: str, db: Session = Depends(get_db)):
    _ensure_project_exists(db, project_id)
    cfg = db.query(CoverConfig).filter(CoverConfig.project_id == project_id).first()
    if not cfg:
        return _COVER_DEFAULTS
    return cfg


@router.put("/cover")
def update_cover_config(project_id: str, body: CoverConfigUpdate, db: Session = Depends(get_db)):
    _ensure_project_exists(db, project_id)
    cfg = db.query(CoverConfig).filter(CoverConfig.project_id == project_id).first()
    if not cfg:
        cfg = CoverConfig(project_id=project_id)
        db.add(cfg)
    for key, val in body.model_dump(exclude_none=True).items():
        setattr(cfg, key, val)
    db.commit()
    return {"ok": True}
