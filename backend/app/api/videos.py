import os
import uuid
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.tables import Project, ProjectVideo
from app.settings import settings

router = APIRouter(prefix="/api/projects/{project_id}/videos", tags=["videos"])

ALLOWED_EXT = {".mp4", ".mov", ".avi", ".webm"}
MAX_UPLOAD_SIZE = 500 * 1024 * 1024  # 500MB


def _ensure_project_exists(db: Session, project_id: str):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")


@router.post("/upload")
async def upload_video(project_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    _ensure_project_exists(db, project_id)

    ext = os.path.splitext(file.filename or "video.mp4")[1].lower()
    if ext not in ALLOWED_EXT:
        raise HTTPException(400, detail=f"Unsupported format: {ext}")

    upload_dir = f"{settings.storage_dir}/uploads/{project_id}"
    os.makedirs(upload_dir, exist_ok=True)

    file_id = str(uuid.uuid4())
    save_path = f"{upload_dir}/{file_id}{ext}"
    content = await file.read()
    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(413, detail="File too large, max 500MB")

    with open(save_path, "wb") as f:
        f.write(content)

    video = ProjectVideo(
        project_id=project_id,
        video_type="upload",
        file_path=save_path,
    )
    db.add(video)
    db.commit()
    return {"id": video.id, "file_path": save_path}


@router.get("")
def list_videos(project_id: str, db: Session = Depends(get_db)):
    _ensure_project_exists(db, project_id)
    videos = db.query(ProjectVideo).filter(
        ProjectVideo.project_id == project_id
    ).all()
    return [{"id": v.id, "video_type": v.video_type, "file_path": v.file_path, "status": v.status} for v in videos]
