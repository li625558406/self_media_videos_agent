from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.tables import (
    Project, ProjectVideo, Transcript, SubtitleConfig,
    CoverConfig, EngineConfig
)
from app.models.schemas import ProjectCreate, ProjectResponse, ProjectDetail
from typing import List

router = APIRouter(prefix="/api/projects", tags=["projects"])


def _ensure_configs(db: Session, project_id: str):
    """Ensure all associated configs exist after project creation"""
    if not db.query(SubtitleConfig).filter_by(project_id=project_id).first():
        db.add(SubtitleConfig(project_id=project_id))
    if not db.query(CoverConfig).filter_by(project_id=project_id).first():
        db.add(CoverConfig(project_id=project_id))
    if not db.query(EngineConfig).filter_by(project_id=project_id).first():
        db.add(EngineConfig(project_id=project_id))
    if not db.query(Transcript).filter_by(project_id=project_id).first():
        db.add(Transcript(project_id=project_id))
    db.commit()


@router.post("", response_model=ProjectResponse)
def create_project(body: ProjectCreate, db: Session = Depends(get_db)):
    project = Project(title=body.title, douyin_url=body.douyin_url)
    db.add(project)
    db.commit()
    db.refresh(project)
    _ensure_configs(db, project.id)
    db.refresh(project)
    return project


@router.get("", response_model=List[ProjectResponse])
def list_projects(db: Session = Depends(get_db)):
    return db.query(Project).order_by(Project.created_at.desc()).all()


@router.get("/{project_id}", response_model=ProjectDetail)
def get_project(project_id: str, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")
    return project


@router.delete("/{project_id}")
def delete_project(project_id: str, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")
    db.delete(project)
    db.commit()
    return {"ok": True}
