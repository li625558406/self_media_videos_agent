from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.tables import Project, Transcript
from app.models.schemas import TranscriptUpdate

router = APIRouter(prefix="/api/projects/{project_id}/transcript", tags=["transcript"])


def _ensure_project_exists(db: Session, project_id: str):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")


@router.get("")
def get_transcript(project_id: str, db: Session = Depends(get_db)):
    _ensure_project_exists(db, project_id)
    t = db.query(Transcript).filter(Transcript.project_id == project_id).first()
    if not t:
        return {"original_text": "", "rewritten_text": "", "edited_text": "", "status": "raw"}
    return t


@router.put("")
def update_transcript(project_id: str, body: TranscriptUpdate, db: Session = Depends(get_db)):
    _ensure_project_exists(db, project_id)
    t = db.query(Transcript).filter(Transcript.project_id == project_id).first()
    if not t:
        t = Transcript(project_id=project_id, edited_text=body.edited_text, status="confirmed")
        db.add(t)
    else:
        t.edited_text = body.edited_text
        t.status = "confirmed"
    db.commit()
    return {"ok": True}
