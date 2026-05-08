from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.tables import Project, Transcript, ProjectStatus
from app.worker.main import start_generation

router = APIRouter(prefix="/api/projects/{project_id}", tags=["generation"])


@router.post("/extract")
def extract_transcript(project_id: str, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")
    if not project.douyin_url:
        raise HTTPException(400, "No douyin_url set")

    project.status = ProjectStatus.extracting.value
    db.commit()
    start_generation(project_id, "extract")
    return {"ok": True}


@router.post("/rewrite")
def rewrite_transcript(project_id: str, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")
    t = db.query(Transcript).filter(Transcript.project_id == project_id).first()
    if not t or not t.original_text:
        raise HTTPException(400, "No original text to rewrite")

    project.status = ProjectStatus.rewriting.value
    db.commit()
    start_generation(project_id, "rewrite")
    return {"ok": True}


@router.post("/generate")
def generate_video(project_id: str, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")

    project.status = ProjectStatus.generating.value
    db.commit()
    start_generation(project_id, "full")
    return {"ok": True}


@router.get("/status")
def get_status(project_id: str, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")
    return {"status": project.status}
