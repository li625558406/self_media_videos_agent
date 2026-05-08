"""Background Worker — runs async Pipeline in a separate thread."""

import asyncio
import threading
from app.pipeline.orchestrator import run_pipeline


def start_generation(project_id: str, mode: str):
    """Start pipeline in a background thread."""
    def _run():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(run_pipeline(project_id, mode))
        except Exception as e:
            from app.models.database import SessionLocal
            from app.models.tables import Project
            from app.api.ws import broadcast
            db = SessionLocal()
            try:
                project = db.query(Project).filter(Project.id == project_id).first()
                if project:
                    project.status = "failed"
                    db.commit()
            finally:
                db.close()
            loop.run_until_complete(
                broadcast(project_id, {"type": "error", "message": str(e)})
            )
        finally:
            loop.close()

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()
