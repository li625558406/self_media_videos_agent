from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Set

router = APIRouter()

# Connection pool: project_id -> set of WebSocket connections
connections: Dict[str, Set[WebSocket]] = {}


async def broadcast(project_id: str, message: dict):
    """Broadcast message to all connections for a project"""
    if project_id in connections:
        stale = set()
        for ws in connections[project_id]:
            try:
                await ws.send_json(message)
            except Exception:
                stale.add(ws)
        connections[project_id] -= stale


@router.websocket("/api/ws/projects/{project_id}/status")
async def project_status_ws(websocket: WebSocket, project_id: str):
    await websocket.accept()
    connections.setdefault(project_id, set()).add(websocket)
    try:
        while True:
            await websocket.receive_text()  # Keep connection alive
    except WebSocketDisconnect:
        connections.get(project_id, set()).discard(websocket)
    except Exception:
        connections.get(project_id, set()).discard(websocket)
