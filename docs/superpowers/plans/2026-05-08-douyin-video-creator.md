# 抖音视频创作工具 — 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一个完整的 Web 应用，输入抖音链接即可通过 AI 改写文案并生成口型同步视频。

**Architecture:** FastAPI 后端 + React 前端 + SQLite 数据库，全 Docker 容器化。核心处理通过异步任务队列编排，每个引擎模块可插拔配置。GPU 通过 NVIDIA Container Toolkit 透传到容器。

**Tech Stack:** Python 3.11 + FastAPI + SQLAlchemy + React 18 + Vite + Tailwind CSS + Docker Compose + FFmpeg + PyTorch

---

## 文件结构

```
douyin-video-creator/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI 入口 + 生命周期
│   │   ├── settings.py              # Pydantic Settings 配置
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── projects.py          # 项目 CRUD
│   │   │   ├── transcript.py        # 文案操作
│   │   │   ├── videos.py            # 视频上传
│   │   │   ├── config.py            # 引擎/字幕/封面配置
│   │   │   ├── generation.py        # 生成触发 + 状态查询
│   │   │   └── ws.py                # WebSocket 进度推送
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── database.py          # SQLAlchemy 引擎 + 会话 + 声明基类
│   │   │   └── schemas.py           # Pydantic request/response 模型
│   │   │   └── tables.py            # ORM 表定义
│   │   ├── pipeline/
│   │   │   ├── __init__.py
│   │   │   ├── orchestrator.py      # Pipeline 编排
│   │   │   └── tasks.py             # 各 Task 实现
│   │   ├── plugins/
│   │   │   ├── __init__.py          # 抽象基类
│   │   │   ├── registry.py          # 引擎注册表
│   │   │   ├── asr/
│   │   │   │   ├── __init__.py
│   │   │   │   └── whisper_asr.py
│   │   │   ├── llm/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── openai_llm.py
│   │   │   │   └── ollama_llm.py
│   │   │   ├── tts/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── edge_tts.py
│   │   │   │   └── cosyvoice_tts.py
│   │   │   └── lipsync/
│   │   │       ├── __init__.py
│   │   │       └── wav2lip.py
│   │   └── worker/
│   │       ├── __init__.py
│   │       └── main.py              # 后台 Worker 事件循环
│   ├── scripts/
│   │   └── download_models.py
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   ├── index.css
│   │   ├── api/
│   │   │   └── client.ts
│   │   ├── hooks/
│   │   │   ├── useProjects.ts
│   │   │   └── useWebSocket.ts
│   │   ├── pages/
│   │   │   ├── ProjectList.tsx
│   │   │   ├── ProjectWorkspace.tsx
│   │   │   └── Settings.tsx
│   │   └── components/
│   │       ├── VideoPreview.tsx
│   │       ├── TranscriptEditor.tsx
│   │       ├── EngineConfig.tsx
│   │       ├── SubtitleConfig.tsx
│   │       ├── CoverConfig.tsx
│   │       ├── ProgressBar.tsx
│   │       └── Layout.tsx
│   ├── index.html
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── Dockerfile
│   └── package.json
├── storage/              # 运行时数据目录
│   ├── uploads/
│   ├── downloads/
│   ├── audio/
│   ├── output/
│   ├── covers/
│   ├── models/
│   └── db/
├── docker-compose.yml
├── .env.example
└── .gitignore
```

---

### Task 1: 项目脚手架 + Docker 基础配置

**Files:**
- Create: `.env.example`
- Create: `.gitignore`
- Create: `docker-compose.yml`
- Create: `backend/Dockerfile`
- Create: `backend/requirements.txt`
- Create: `frontend/Dockerfile`
- Create: `frontend/package.json`
- Create: `frontend/vite.config.ts`
- Create: `frontend/tsconfig.json`
- Create: `frontend/tsconfig.node.json`
- Create: `frontend/tailwind.config.js`
- Create: `frontend/postcss.config.js`
- Create: `frontend/index.html`
- Create: Storage directories

- [ ] **Step 1: Create `.env.example`**

```bash
mkdir -p storage/{uploads,downloads,audio,output,covers,models,db}
```

```properties
# LLM 配置
LLM_ENGINE=openai
OPENAI_API_KEY=
OPENAI_BASE_URL=https://api.openai.com/v1
CLAUDE_API_KEY=
OLLAMA_BASE_URL=http://host.docker.internal:11434

# TTS 配置
TTS_ENGINE=edge

# ASR 配置
ASR_ENGINE=whisper

# LipSync 配置
LIPSYNC_ENGINE=wav2lip

# 存储路径
STORAGE_DIR=/app/storage
```

- [ ] **Step 2: Create `.gitignore`**

```
.env
storage/
__pycache__/
*.pyc
node_modules/
dist/
.DS_Store
```

- [ ] **Step 3: Create `backend/requirements.txt`**

```
fastapi==0.115.0
uvicorn[standard]==0.30.0
sqlalchemy==2.0.35
aiosqlite==0.20.0
pydantic==2.9.0
pydantic-settings==2.5.0
python-multipart==0.0.12
httpx==0.27.0
openai==1.51.0
websockets==13.0
ffmpeg-python==0.2.0
```
<!-- whisper, torch, opencv 等 GPU 依赖在 Dockerfile 中单独安装 -->

- [ ] **Step 4: Create `backend/Dockerfile`**

```dockerfile
FROM nvidia/cuda:12.4.1-runtime-ubuntu22.04

RUN apt-get update && apt-get install -y \
    python3.11 python3.11-dev python3-pip ffmpeg git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# 可选 GPU 依赖（按需安装）
RUN pip3 install --no-cache-dir torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124
RUN pip3 install --no-cache-dir opencv-python-headless

COPY . .

RUN mkdir -p /app/storage

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

- [ ] **Step 5: Create `frontend/Dockerfile`**

```dockerfile
FROM node:20-alpine AS builder
WORKDIR /app
COPY package.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

- [ ] **Step 6: Create `frontend/package.json`**

```json
{
  "name": "douyin-video-creator-frontend",
  "private": true,
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "react-router-dom": "^6.26.0"
  },
  "devDependencies": {
    "@types/react": "^18.3.4",
    "@types/react-dom": "^18.3.0",
    "@vitejs/plugin-react": "^4.3.1",
    "autoprefixer": "^10.4.20",
    "postcss": "^8.4.41",
    "tailwindcss": "^3.4.10",
    "typescript": "^5.5.4",
    "vite": "^5.4.2"
  }
}
```

- [ ] **Step 7: Create `frontend/vite.config.ts`**

```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': 'http://backend:8000',
      '/ws': 'ws://backend:8000',
    },
  },
})
```

- [ ] **Step 8: Create `frontend/tsconfig.json`**

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "isolatedModules": true,
    "moduleDetection": "force",
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": false,
    "noUnusedParameters": false
  },
  "include": ["src"]
}
```

- [ ] **Step 9: Create `frontend/tsconfig.node.json`**

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "lib": ["ES2023"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "isolatedModules": true,
    "moduleDetection": "force",
    "noEmit": true,
    "strict": true,
    "noUnusedLocals": false,
    "noUnusedParameters": false
  },
  "include": ["vite.config.ts"]
}
```

- [ ] **Step 10: Create `frontend/tailwind.config.js`**

```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {},
  },
  plugins: [],
}
```

- [ ] **Step 11: Create `frontend/postcss.config.js`**

```javascript
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
```

- [ ] **Step 12: Create `frontend/index.html`**

```html
<!DOCTYPE html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>短视频创作工具</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

- [ ] **Step 13: Create `docker-compose.yml`**

```yaml
services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    volumes:
      - ./storage:/app/storage
    env_file:
      - .env
    environment:
      - CUDA_VISIBLE_DEVICES=0
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              capabilities: [gpu]
    restart: unless-stopped

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    ports:
      - "3000:80"
    depends_on:
      - backend
    restart: unless-stopped
```

- [ ] **Step 14: Commit**

```bash
git init
git add -A
git commit -m "chore: project scaffolding with Docker Compose"
```

---

### Task 2: 后端配置 + 数据模型

**Files:**
- Create: `backend/app/__init__.py`
- Create: `backend/app/settings.py`
- Create: `backend/app/models/__init__.py`
- Create: `backend/app/models/database.py`
- Create: `backend/app/models/tables.py`
- Create: `backend/app/models/schemas.py`

- [ ] **Step 1: Create `backend/app/__init__.py`** (empty)

- [ ] **Step 2: Create `backend/app/settings.py`**

```python
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # LLM
    llm_engine: str = "openai"
    openai_api_key: Optional[str] = None
    openai_base_url: str = "https://api.openai.com/v1"
    claude_api_key: Optional[str] = None
    ollama_base_url: str = "http://localhost:11434"

    # TTS
    tts_engine: str = "edge"

    # ASR
    asr_engine: str = "whisper"

    # LipSync
    lipsync_engine: str = "wav2lip"

    # Storage
    storage_dir: str = "/app/storage"

    @property
    def db_path(self) -> str:
        return f"{self.storage_dir}/db/app.db"

settings = Settings()
```

- [ ] **Step 3: Create `backend/app/models/__init__.py`** (empty)

- [ ] **Step 4: Create `backend/app/models/database.py`**

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.settings import settings
import os

os.makedirs(os.path.dirname(settings.db_path), exist_ok=True)

engine = create_engine(
    f"sqlite:///{settings.db_path}",
    connect_args={"check_same_thread": False},
    echo=False,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    import app.models.tables  # noqa
    Base.metadata.create_all(bind=engine)
```

- [ ] **Step 5: Create `backend/app/models/tables.py`**

```python
import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Text, Float, Boolean, Integer,
    ForeignKey, Enum, DateTime, JSON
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


# --- Tables ---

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
    project_id = Column(String, ForeignKey("projects.id"))
    type = Column(String)
    file_path = Column(String)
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
```

- [ ] **Step 6: Create `backend/app/models/schemas.py`**

```python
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
```

---

### Task 3: 后端 API — 核心路由

**Files:**
- Create: `backend/app/api/__init__.py`
- Create: `backend/app/api/projects.py`
- Create: `backend/app/api/transcript.py`
- Create: `backend/app/api/videos.py`
- Create: `backend/app/api/config.py`
- Create: `backend/app/main.py`

- [ ] **Step 1: Create `backend/app/api/__init__.py`** (empty)

- [ ] **Step 2: Create `backend/app/api/projects.py`**

```python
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
    """在创建项目后，确保所有关联配置存在"""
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
```

- [ ] **Step 3: Create `backend/app/api/transcript.py`**

```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.tables import Transcript
from app.models.schemas import TranscriptUpdate

router = APIRouter(prefix="/api/projects/{project_id}/transcript", tags=["transcript"])


@router.get("")
def get_transcript(project_id: str, db: Session = Depends(get_db)):
    t = db.query(Transcript).filter(Transcript.project_id == project_id).first()
    if not t:
        return {"original_text": "", "rewritten_text": "", "edited_text": "", "status": "raw"}
    return t


@router.put("")
def update_transcript(project_id: str, body: TranscriptUpdate, db: Session = Depends(get_db)):
    t = db.query(Transcript).filter(Transcript.project_id == project_id).first()
    if not t:
        t = Transcript(project_id=project_id, edited_text=body.edited_text, status="confirmed")
        db.add(t)
    else:
        t.edited_text = body.edited_text
        t.status = "confirmed"
    db.commit()
    return {"ok": True}
```

- [ ] **Step 4: Create `backend/app/api/videos.py`**

```python
import os
import uuid
from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.tables import ProjectVideo
from app.settings import settings

router = APIRouter(prefix="/api/projects/{project_id}/videos", tags=["videos"])

ALLOWED_EXT = {".mp4", ".mov", ".avi", ".webm"}


@router.post("/upload")
async def upload_video(project_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    ext = os.path.splitext(file.filename or "video.mp4")[1].lower()
    if ext not in ALLOWED_EXT:
        return {"error": f"Unsupported format: {ext}"}, 400

    upload_dir = f"{settings.storage_dir}/uploads/{project_id}"
    os.makedirs(upload_dir, exist_ok=True)

    file_id = str(uuid.uuid4())
    save_path = f"{upload_dir}/{file_id}{ext}"
    content = await file.read()
    with open(save_path, "wb") as f:
        f.write(content)

    video = ProjectVideo(
        project_id=project_id,
        type="upload",
        file_path=save_path,
    )
    db.add(video)
    db.commit()
    return {"id": video.id, "file_path": save_path}


@router.get("")
def list_videos(project_id: str, db: Session = Depends(get_db)):
    videos = db.query(ProjectVideo).filter(
        ProjectVideo.project_id == project_id
    ).all()
    return [{"id": v.id, "type": v.type, "file_path": v.file_path, "status": v.status} for v in videos]
```

- [ ] **Step 5: Create `backend/app/api/config.py`**

```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.tables import EngineConfig, SubtitleConfig, CoverConfig
from app.models.schemas import EngineConfigUpdate, SubtitleConfigUpdate, CoverConfigUpdate

router = APIRouter(prefix="/api/projects/{project_id}/config", tags=["config"])

# --- Engine Config ---

@router.get("/engine")
def get_engine_config(project_id: str, db: Session = Depends(get_db)):
    cfg = db.query(EngineConfig).filter(EngineConfig.project_id == project_id).first()
    return cfg or {}


@router.put("/engine")
def update_engine_config(project_id: str, body: EngineConfigUpdate, db: Session = Depends(get_db)):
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
    cfg = db.query(SubtitleConfig).filter(SubtitleConfig.project_id == project_id).first()
    return cfg or {}


@router.put("/subtitle")
def update_subtitle_config(project_id: str, body: SubtitleConfigUpdate, db: Session = Depends(get_db)):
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
    cfg = db.query(CoverConfig).filter(CoverConfig.project_id == project_id).first()
    return cfg or {}


@router.put("/cover")
def update_cover_config(project_id: str, body: CoverConfigUpdate, db: Session = Depends(get_db)):
    cfg = db.query(CoverConfig).filter(CoverConfig.project_id == project_id).first()
    if not cfg:
        cfg = CoverConfig(project_id=project_id)
        db.add(cfg)
    for key, val in body.model_dump(exclude_none=True).items():
        setattr(cfg, key, val)
    db.commit()
    return {"ok": True}
```

- [ ] **Step 6: Create `backend/app/main.py`**

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.models.database import init_db
from app.api import projects, transcript, videos, config, generation


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Douyin Video Creator", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects.router)
app.include_router(transcript.router)
app.include_router(videos.router)
app.include_router(config.router)
app.include_router(generation.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
```

---

### Task 4: 后端 API — 生成 + WebSocket

**Files:**
- Create: `backend/app/api/generation.py`
- Create: `backend/app/api/ws.py`

- [ ] **Step 1: Create `backend/app/api/generation.py`**

```python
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
        return {"error": "No douyin_url set"}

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
        return {"error": "No original text to rewrite"}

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
```

- [ ] **Step 2: Create `backend/app/api/ws.py`**

```python
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Set
import json

router = APIRouter()

# 连接池: project_id -> set of WebSocket connections
connections: Dict[str, Set[WebSocket]] = {}


async def broadcast(project_id: str, message: dict):
    """向项目所有连接广播消息"""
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
            await websocket.receive_text()  # 保持连接
    except WebSocketDisconnect:
        connections.get(project_id, set()).discard(websocket)
```

---

### Task 5: 插件引擎系统

**Files:**
- Create: `backend/app/plugins/__init__.py`
- Create: `backend/app/plugins/registry.py`
- Create: `backend/app/plugins/asr/__init__.py`
- Create: `backend/app/plugins/asr/whisper_asr.py`
- Create: `backend/app/plugins/llm/__init__.py`
- Create: `backend/app/plugins/llm/openai_llm.py`
- Create: `backend/app/plugins/llm/ollama_llm.py`
- Create: `backend/app/plugins/tts/__init__.py`
- Create: `backend/app/plugins/tts/edge_tts.py`
- Create: `backend/app/plugins/tts/cosyvoice_tts.py`
- Create: `backend/app/plugins/lipsync/__init__.py`
- Create: `backend/app/plugins/lipsync/wav2lip.py`

- [ ] **Step 1: Create abstract base classes in `backend/app/plugins/__init__.py`**

```python
from abc import ABC, abstractmethod
from typing import Optional


class ASREngine(ABC):
    @abstractmethod
    async def transcribe(self, audio_path: str, lang: str = "zh") -> str:
        ...


class LLMEngine(ABC):
    @abstractmethod
    async def rewrite(
        self, text: str, style_prompt: Optional[str] = None
    ) -> str:
        ...


class TTSEngine(ABC):
    @abstractmethod
    async def synthesize(self, text: str, output_path: str) -> str:
        """返回音频文件路径"""
        ...


class LipSyncEngine(ABC):
    @abstractmethod
    async def sync(
        self, video_path: str, audio_path: str, output_path: str
    ) -> str:
        """返回口型同步后的视频路径"""
        ...
```

- [ ] **Step 2: Create `backend/app/plugins/registry.py`**

```python
from typing import Type, Optional
from app.plugins import ASREngine, LLMEngine, TTSEngine, LipSyncEngine
from app.plugins.asr.whisper_asr import WhisperASR
from app.plugins.llm.openai_llm import OpenAILLM
from app.plugins.llm.ollama_llm import OllamaLLM
from app.plugins.tts.edge_tts import EdgeTTS
from app.plugins.tts.cosyvoice_tts import CosyVoiceTTS
from app.plugins.lipsync.wav2lip import Wav2Lip

_registry = {
    "asr": {"whisper": WhisperASR},
    "llm": {"openai": OpenAILLM, "ollama": OllamaLLM},
    "tts": {"edge": EdgeTTS, "cosyvoice": CosyVoiceTTS},
    "lipsync": {"wav2lip": Wav2Lip},
}


def get_engine(category: str, name: str, **kwargs) -> object:
    engines = _registry.get(category, {})
    cls = engines.get(name)
    if not cls:
        raise ValueError(f"Unknown {category} engine: {name}, available: {list(engines.keys())}")
    return cls(**kwargs)
```

- [ ] **Step 3: Create `backend/app/plugins/asr/__init__.py`** (empty)

- [ ] **Step 4: Create `backend/app/plugins/asr/whisper_asr.py`**

```python
import os
import subprocess
from app.plugins import ASREngine
from app.settings import settings


class WhisperASR(ASREngine):
    def __init__(self, model_size: str = "base"):
        self.model_size = model_size
        self._model = None

    def _lazy_load(self):
        if self._model is None:
            import whisper
            model_path = f"{settings.storage_dir}/models/whisper-{self.model_size}"
            self._model = whisper.load_model(self.model_size, download_root=model_path)

    async def transcribe(self, audio_path: str, lang: str = "zh") -> str:
        self._lazy_load()
        result = self._model.transcribe(audio_path, language=lang)
        return result.get("text", "").strip()
```

- [ ] **Step 5: Create `backend/app/plugins/llm/__init__.py`** (empty)

- [ ] **Step 6: Create `backend/app/plugins/llm/openai_llm.py`**

```python
from openai import AsyncOpenAI
from app.plugins import LLMEngine
from app.settings import settings
from typing import Optional


class OpenAILLM(LLMEngine):
    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=settings.openai_api_key or "sk-placeholder",
            base_url=settings.openai_base_url,
        )
        self.model = "gpt-4o"

    async def rewrite(self, text: str, style_prompt: Optional[str] = None) -> str:
        prompt = style_prompt or (
            "你是一个短视频文案改写专家。请将下面的视频文案进行改写，"
            "保持口语化、有节奏感，适合口播。直接返回改写后的文案，不要任何额外说明。\n\n"
            f"原文：\n{text}"
        )
        resp = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        )
        return resp.choices[0].message.content.strip()
```

- [ ] **Step 7: Create `backend/app/plugins/llm/ollama_llm.py`**

```python
import httpx
from app.plugins import LLMEngine
from app.settings import settings
from typing import Optional


class OllamaLLM(LLMEngine):
    def __init__(self, model: str = "qwen2.5:7b"):
        self.model = model
        self.base_url = settings.ollama_base_url

    async def rewrite(self, text: str, style_prompt: Optional[str] = None) -> str:
        prompt = style_prompt or (
            "你是一个短视频文案改写专家。请将下面的视频文案进行改写，"
            "保持口语化、有节奏感，适合口播。直接返回改写后的文案，不要任何额外说明。\n\n"
            f"原文：\n{text}"
        )
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                    "stream": False,
                },
                timeout=120,
            )
            return resp.json()["message"]["content"].strip()
```

- [ ] **Step 8: Create `backend/app/plugins/tts/__init__.py`** (empty)

- [ ] **Step 9: Create `backend/app/plugins/tts/edge_tts.py`**

```python
import asyncio
import edge_tts
from app.plugins import TTSEngine


class EdgeTTS(TTSEngine):
    def __init__(self, voice: str = "zh-CN-XiaoxiaoNeural"):
        self.voice = voice

    async def synthesize(self, text: str, output_path: str) -> str:
        communicate = edge_tts.Communicate(text, self.voice)
        await communicate.save(output_path)
        return output_path
```

- [ ] **Step 10: Create `backend/app/plugins/tts/cosyvoice_tts.py`**

```python
from app.plugins import TTSEngine
from app.settings import settings
import os


class CosyVoiceTTS(TTSEngine):
    def __init__(self, model_dir: str = ""):
        self.model_dir = model_dir or f"{settings.storage_dir}/models/CosyVoice"
        self._model = None

    def _lazy_load(self):
        if self._model is None:
            from cosyvoice.cli.cosyvoice import CosyVoice
            self._model = CosyVoice(self.model_dir)

    async def synthesize(self, text: str, output_path: str) -> str:
        self._lazy_load()
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        # CosyVoice 是同步调用，在线程池执行
        import functools
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            functools.partial(self._model.inference, text, output_path)
        )
        return output_path
```

- [ ] **Step 11: Create `backend/app/plugins/lipsync/__init__.py`** (empty)

- [ ] **Step 12: Create `backend/app/plugins/lipsync/wav2lip.py`**

```python
import os
import subprocess
from app.plugins import LipSyncEngine
from app.settings import settings


class Wav2Lip(LipSyncEngine):
    def __init__(self):
        self.repo_dir = f"{settings.storage_dir}/models/Wav2Lip"
        self.checkpoint = f"{self.repo_dir}/wav2lip_gan.pth"
        self._ensure_cloned = False

    def _ensure_repo(self):
        if self._ensure_cloned:
            return
        if not os.path.exists(self.repo_dir):
            subprocess.run([
                "git", "clone", "https://github.com/Rudrabha/Wav2Lip.git",
                self.repo_dir
            ], check=True)
        if not os.path.exists(self.checkpoint):
            # 下载预训练权重
            subprocess.run([
                "wget", "-O", self.checkpoint,
                "https://github.com/Rudrabha/Wav2Lip/releases/download/v0.1/wav2lip_gan.pth"
            ], check=True)
        self._ensure_cloned = True

    async def sync(self, video_path: str, audio_path: str, output_path: str) -> str:
        self._ensure_repo()
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Wav2Lip 推理
        cmd = [
            "python3", f"{self.repo_dir}/inference.py",
            "--checkpoint_path", self.checkpoint,
            "--face", video_path,
            "--audio", audio_path,
            "--outfile", output_path,
        ]
        subprocess.run(cmd, check=True, cwd=self.repo_dir)
        return output_path
```

---

### Task 6: Pipeline 编排 + Worker

**Files:**
- Create: `backend/app/pipeline/__init__.py`
- Create: `backend/app/pipeline/orchestrator.py`
- Create: `backend/app/pipeline/tasks.py`
- Create: `backend/app/worker/__init__.py`
- Create: `backend/app/worker/main.py`

- [ ] **Step 1: Create `backend/app/pipeline/__init__.py`** (empty)

- [ ] **Step 2: Create `backend/app/pipeline/tasks.py`**

```python
"""Pipeline 中各 Task 的实现。每个 Task 是独立可执行的步骤。"""

import os
import subprocess
from app.settings import settings
from app.models.database import SessionLocal
from app.models.tables import Project, Transcript, ProjectVideo, EngineConfig, SubtitleConfig, CoverConfig
from app.plugins.registry import get_engine
from app.api.ws import broadcast


async def task_extract(project_id: str):
    """下载抖音视频 → Whisper 语音识别 → 写入 original_text"""
    db = SessionLocal()
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project or not project.douyin_url:
            raise ValueError("No douyin_url")

        await broadcast(project_id, {"type": "task_done", "task": "extract", "progress": 10, "message": "正在下载抖音视频..."})

        # 1. 下载视频
        dl_dir = f"{settings.storage_dir}/downloads/{project_id}"
        os.makedirs(dl_dir, exist_ok=True)
        subprocess.run([
            "yt-dlp", "-o", f"{dl_dir}/video.%(ext)s",
            "--merge-output-format", "mp4",
            project.douyin_url
        ], check=True, capture_output=True)

        await broadcast(project_id, {"type": "progress", "task": "extract", "progress": 40, "message": "视频下载完成，正在提取音频..."})

        # 2. 提取音频
        video_files = [f for f in os.listdir(dl_dir) if f.endswith(".mp4")]
        if not video_files:
            raise FileNotFoundError("No video downloaded")
        video_path = os.path.join(dl_dir, video_files[0])
        audio_path = f"{dl_dir}/audio.wav"
        subprocess.run([
            "ffmpeg", "-i", video_path, "-vn", "-acodec", "pcm_s16le",
            "-ar", "16000", "-ac", "1", audio_path, "-y"
        ], check=True, capture_output=True)

        # 记录源视频
        src_video = ProjectVideo(project_id=project_id, type="source", file_path=video_path)
        db.add(src_video)

        await broadcast(project_id, {"type": "progress", "task": "extract", "progress": 60, "message": "正在语音识别..."})

        # 3. ASR
        cfg = db.query(EngineConfig).filter(EngineConfig.project_id == project_id).first()
        asr = get_engine("asr", cfg.asr_engine if cfg else "whisper")
        text = await asr.transcribe(audio_path)

        await broadcast(project_id, {"type": "progress", "task": "extract", "progress": 90, "message": "文案提取完成"})

        # 4. 保存文案
        t = db.query(Transcript).filter(Transcript.project_id == project_id).first()
        if not t:
            t = Transcript(project_id=project_id)
            db.add(t)
        t.original_text = text
        t.status = "raw"
        project.status = "rewriting"
        db.commit()

        await broadcast(project_id, {"type": "task_done", "task": "extract", "progress": 100, "message": "文案提取完成"})
    finally:
        db.close()


async def task_rewrite(project_id: str):
    """LLM 改写文案"""
    db = SessionLocal()
    try:
        t = db.query(Transcript).filter(Transcript.project_id == project_id).first()
        if not t or not t.original_text:
            raise ValueError("No original text")

        cfg = db.query(EngineConfig).filter(EngineConfig.project_id == project_id).first()
        llm = get_engine("llm", cfg.llm_engine if cfg else "openai")

        await broadcast(project_id, {"type": "progress", "task": "rewrite", "progress": 30, "message": "AI 正在改写文案..."})

        rewritten = await llm.rewrite(t.original_text)

        await broadcast(project_id, {"type": "progress", "task": "rewrite", "progress": 80, "message": "改写完成"})

        t.rewritten_text = rewritten
        t.status = "rewritten"
        project = db.query(Project).filter(Project.id == project_id).first()
        project.status = "waiting_confirm"
        db.commit()

        await broadcast(project_id, {"type": "task_done", "task": "rewrite", "progress": 100, "message": "AI 改写完成，请确认文案"})
    finally:
        db.close()


async def task_full(project_id: str):
    """完整 Pipeline: 假设文案已确认，执行 TTS → LipSync → Package"""
    db = SessionLocal()
    try:
        t = db.query(Transcript).filter(Transcript.project_id == project_id).first()
        text = t.edited_text or t.rewritten_text or t.original_text

        cfg = db.query(EngineConfig).filter(EngineConfig.project_id == project_id).first()
        tts_name = cfg.tts_engine if cfg else "edge"
        lipsync_name = cfg.lipsync_engine if cfg else "wav2lip"

        project = db.query(Project).filter(Project.id == project_id).first()
        project.status = "generating"

        # 1. TTS
        await broadcast(project_id, {"type": "progress", "task": "tts", "progress": 10, "message": "正在生成语音..."})
        audio_dir = f"{settings.storage_dir}/audio/{project_id}"
        os.makedirs(audio_dir, exist_ok=True)
        audio_path = f"{audio_dir}/speech.wav"
        tts = get_engine("tts", tts_name)
        await tts.synthesize(text, audio_path)

        await broadcast(project_id, {"type": "task_done", "task": "tts", "progress": 100, "message": "语音生成完成"})

        # 2. 找到用户上传视频
        upload_video = db.query(ProjectVideo).filter(
            ProjectVideo.project_id == project_id,
            ProjectVideo.type == "upload"
        ).first()
        if not upload_video:
            raise ValueError("No uploaded video for lip-sync")

        # 3. LipSync
        await broadcast(project_id, {"type": "progress", "task": "lipsync", "progress": 10, "message": "正在进行口型同步..."})
        output_dir = f"{settings.storage_dir}/output/{project_id}"
        os.makedirs(output_dir, exist_ok=True)
        sync_path = f"{output_dir}/lipsync.mp4"
        lipsync = get_engine("lipsync", lipsync_name)
        await lipsync.sync(upload_video.file_path, audio_path, sync_path)

        await broadcast(project_id, {"type": "task_done", "task": "lipsync", "progress": 100, "message": "口型同步完成"})

        # 4. 叠加字幕
        sub_cfg = db.query(SubtitleConfig).filter(SubtitleConfig.project_id == project_id).first()
        final_path = f"{output_dir}/final.mp4"
        if sub_cfg and sub_cfg.enabled:
            # 生成字幕 SRT
            srt_path = _generate_srt(text, audio_path, f"{output_dir}/subtitle.srt")
            subprocess.run([
                "ffmpeg", "-i", sync_path,
                "-vf", f"subtitles={srt_path}:force_style='FontSize={sub_cfg.font_size},PrimaryColour={sub_cfg.color[1:]},OutlineColour={sub_cfg.stroke_color[1:]},BorderStyle=3'",
                "-c:a", "copy", final_path, "-y"
            ], check=True, capture_output=True)
        else:
            subprocess.run(["ffmpeg", "-i", sync_path, "-c", "copy", final_path, "-y"], check=True)

        # 5. 记录成品
        output_video = ProjectVideo(project_id=project_id, type="output", file_path=final_path)
        db.add(output_video)
        project.status = "done"
        db.commit()

        await broadcast(project_id, {"type": "done", "progress": 100, "message": "视频生成完成！"})
    finally:
        db.close()


def _generate_srt(text: str, audio_path: str, srt_path: str) -> str:
    """根据文本和音频时长生成简单 SRT 字幕文件"""
    import math
    import subprocess

    # 获取音频时长
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", audio_path],
        capture_output=True, text=True
    )
    total_duration = float(result.stdout.strip())

    # 按句子分割
    import re
    sentences = re.split(r'[。！？\n]', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    if not sentences:
        sentences = [text]

    segment_duration = total_duration / len(sentences)

    def _ts(sec):
        h = int(sec // 3600)
        m = int((sec % 3600) // 60)
        s = int(sec % 60)
        ms = int((sec - int(sec)) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    lines = []
    for i, sentence in enumerate(sentences):
        start = i * segment_duration
        end = min((i + 1) * segment_duration, total_duration)
        lines.append(f"{i+1}\n{_ts(start)} --> {_ts(end)}\n{sentence}\n")

    with open(srt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return srt_path
```

- [ ] **Step 3: Create `backend/app/pipeline/orchestrator.py`**

```python
"""Pipeline 编排器 — 根据项目当前状态决定执行哪些 Task。"""

from app.pipeline.tasks import task_extract, task_rewrite, task_full


async def run_pipeline(project_id: str, mode: str):
    """根据 mode 执行对应 Task"""
    if mode == "extract":
        await task_extract(project_id)
    elif mode == "rewrite":
        await task_rewrite(project_id)
    elif mode == "full":
        await task_full(project_id)
    else:
        raise ValueError(f"Unknown pipeline mode: {mode}")
```

- [ ] **Step 4: Create `backend/app/worker/__init__.py`** (empty)

- [ ] **Step 5: Create `backend/app/worker/main.py`**

```python
"""后台 Worker — 在独立线程中运行异步 Pipeline。"""

import asyncio
import threading
from app.pipeline.orchestrator import run_pipeline


def start_generation(project_id: str, mode: str):
    """在后台线程中启动 Pipeline"""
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
            # 把错误转为 asyncio 事件循环广播
            loop.run_until_complete(
                broadcast(project_id, {"type": "error", "message": str(e)})
            )
        finally:
            loop.close()

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()
```

---

### Task 7: 前端核心 — API 客户端 + Hooks

**Files:**
- Create: `frontend/src/main.tsx`
- Create: `frontend/src/index.css`
- Create: `frontend/src/App.tsx`
- Create: `frontend/src/api/client.ts`
- Create: `frontend/src/hooks/useProjects.ts`
- Create: `frontend/src/hooks/useWebSocket.ts`

- [ ] **Step 1: Create `frontend/src/main.tsx`**

```tsx
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
```

- [ ] **Step 2: Create `frontend/src/index.css`**

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

body {
  @apply bg-gray-50 text-gray-900;
}
```

- [ ] **Step 3: Create `frontend/src/App.tsx`**

```tsx
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import ProjectList from './pages/ProjectList'
import ProjectWorkspace from './pages/ProjectWorkspace'
import Settings from './pages/Settings'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Navigate to="/projects" replace />} />
          <Route path="/projects" element={<ProjectList />} />
          <Route path="/projects/:id" element={<ProjectWorkspace />} />
          <Route path="/settings" element={<Settings />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
```

- [ ] **Step 4: Create `frontend/src/api/client.ts`**

```typescript
const BASE = '/api'

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: res.statusText }))
    throw new Error(err.detail || err.error || 'Request failed')
  }
  return res.json()
}

export const api = {
  // Projects
  listProjects: () => request<any[]>('/projects'),
  getProject: (id: string) => request<any>(`/projects/${id}`),
  createProject: (data: { title?: string; douyin_url?: string }) =>
    request<any>('/projects', { method: 'POST', body: JSON.stringify(data) }),
  deleteProject: (id: string) =>
    request<any>(`/projects/${id}`, { method: 'DELETE' }),

  // Transcript
  getTranscript: (pid: string) => request<any>(`/projects/${pid}/transcript`),
  updateTranscript: (pid: string, data: { edited_text: string }) =>
    request<any>(`/projects/${pid}/transcript`, { method: 'PUT', body: JSON.stringify(data) }),

  // Videos
  uploadVideo: async (pid: string, file: File) => {
    const form = new FormData()
    form.append('file', file)
    const res = await fetch(`${BASE}/projects/${pid}/videos/upload`, { method: 'POST', body: form })
    if (!res.ok) throw new Error('Upload failed')
    return res.json()
  },
  listVideos: (pid: string) => request<any[]>(`/projects/${pid}/videos`),

  // Config
  getEngineConfig: (pid: string) => request<any>(`/projects/${pid}/config/engine`),
  updateEngineConfig: (pid: string, data: any) =>
    request<any>(`/projects/${pid}/config/engine`, { method: 'PUT', body: JSON.stringify(data) }),
  getSubtitleConfig: (pid: string) => request<any>(`/projects/${pid}/config/subtitle`),
  updateSubtitleConfig: (pid: string, data: any) =>
    request<any>(`/projects/${pid}/config/subtitle`, { method: 'PUT', body: JSON.stringify(data) }),
  getCoverConfig: (pid: string) => request<any>(`/projects/${pid}/config/cover`),
  updateCoverConfig: (pid: string, data: any) =>
    request<any>(`/projects/${pid}/config/cover`, { method: 'PUT', body: JSON.stringify(data) }),

  // Generation
  extract: (pid: string) => request<any>(`/projects/${pid}/extract`, { method: 'POST' }),
  rewrite: (pid: string) => request<any>(`/projects/${pid}/rewrite`, { method: 'POST' }),
  generate: (pid: string) => request<any>(`/projects/${pid}/generate`, { method: 'POST' }),
  getStatus: (pid: string) => request<any>(`/projects/${pid}/status`),

  // Settings
  getSettings: () => request<any>('/settings'),
  updateSettings: (data: any) =>
    request<any>('/settings', { method: 'PUT', body: JSON.stringify(data) }),
}
```

- [ ] **Step 5: Create `frontend/src/hooks/useProjects.ts`**

```typescript
import { useState, useEffect, useCallback } from 'react'
import { api } from '../api/client'

export function useProjects() {
  const [projects, setProjects] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  const load = useCallback(async () => {
    try {
      const data = await api.listProjects()
      setProjects(data)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { load() }, [load])

  const create = useCallback(async (data: { title?: string; douyin_url?: string }) => {
    const p = await api.createProject(data)
    setProjects(prev => [p, ...prev])
    return p
  }, [])

  const remove = useCallback(async (id: string) => {
    await api.deleteProject(id)
    setProjects(prev => prev.filter(p => p.id !== id))
  }, [])

  return { projects, loading, create, remove, refresh: load }
}
```

- [ ] **Step 6: Create `frontend/src/hooks/useWebSocket.ts`**

```typescript
import { useEffect, useRef, useState } from 'react'

interface WSMessage {
  type: 'progress' | 'task_done' | 'task_failed' | 'done' | 'error'
  task?: string
  progress?: number
  message?: string
}

export function useWebSocket(projectId: string | undefined) {
  const [lastMessage, setLastMessage] = useState<WSMessage | null>(null)
  const wsRef = useRef<WebSocket | null>(null)

  useEffect(() => {
    if (!projectId) return

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = window.location.host
    const ws = new WebSocket(`${protocol}//${host}/api/ws/projects/${projectId}/status`)
    wsRef.current = ws

    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data) as WSMessage
      setLastMessage(msg)
    }

    ws.onclose = () => {
      wsRef.current = null
    }

    return () => {
      ws.close()
    }
  }, [projectId])

  return { lastMessage }
}
```

---

### Task 8: 前端页面 + 组件

**Files:**
- Create: `frontend/src/components/Layout.tsx`
- Create: `frontend/src/pages/ProjectList.tsx`
- Create: `frontend/src/pages/ProjectWorkspace.tsx`
- Create: `frontend/src/pages/Settings.tsx`
- Create: `frontend/src/components/VideoPreview.tsx`
- Create: `frontend/src/components/TranscriptEditor.tsx`
- Create: `frontend/src/components/EngineConfig.tsx`
- Create: `frontend/src/components/SubtitleConfig.tsx`
- Create: `frontend/src/components/CoverConfig.tsx`
- Create: `frontend/src/components/ProgressBar.tsx`

- [ ] **Step 1: Create `frontend/src/components/Layout.tsx`**

```tsx
import { Outlet, Link, useLocation } from 'react-router-dom'

export default function Layout() {
  const location = useLocation()

  const nav = [
    { to: '/projects', label: '项目' },
    { to: '/settings', label: '设置' },
  ]

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-6xl mx-auto px-4 h-14 flex items-center justify-between">
          <Link to="/projects" className="text-lg font-bold text-blue-600">
            短视频创作工具
          </Link>
          <nav className="flex gap-4">
            {nav.map(n => (
              <Link
                key={n.to}
                to={n.to}
                className={`text-sm font-medium ${
                  location.pathname.startsWith(n.to)
                    ? 'text-blue-600'
                    : 'text-gray-600 hover:text-gray-900'
                }`}
              >
                {n.label}
              </Link>
            ))}
          </nav>
        </div>
      </header>
      <main className="max-w-6xl mx-auto px-4 py-6">
        <Outlet />
      </main>
    </div>
  )
}
```

- [ ] **Step 2: Create `frontend/src/pages/ProjectList.tsx`**

```tsx
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useProjects } from '../hooks/useProjects'

export default function ProjectList() {
  const { projects, loading, create, remove } = useProjects()
  const navigate = useNavigate()
  const [showCreate, setShowCreate] = useState(false)
  const [url, setUrl] = useState('')
  const [title, setTitle] = useState('')

  const handleCreate = async () => {
    const p = await create({ title: title || undefined, douyin_url: url || undefined })
    setShowCreate(false)
    setUrl('')
    setTitle('')
    navigate(`/projects/${p.id}`)
  }

  if (loading) return <div className="text-center py-10 text-gray-500">加载中...</div>

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">项目列表</h1>
        <button
          onClick={() => setShowCreate(true)}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm hover:bg-blue-700"
        >
          新建项目
        </button>
      </div>

      {showCreate && (
        <div className="bg-white rounded-lg shadow p-4 mb-6 space-y-3">
          <input
            placeholder="抖音链接（可选）"
            value={url}
            onChange={e => setUrl(e.target.value)}
            className="w-full border rounded px-3 py-2 text-sm"
          />
          <input
            placeholder="项目标题（可选）"
            value={title}
            onChange={e => setTitle(e.target.value)}
            className="w-full border rounded px-3 py-2 text-sm"
          />
          <div className="flex gap-2">
            <button onClick={handleCreate} className="bg-blue-600 text-white px-4 py-2 rounded text-sm">
              创建
            </button>
            <button onClick={() => setShowCreate(false)} className="text-gray-500 px-4 py-2 text-sm">
              取消
            </button>
          </div>
        </div>
      )}

      {projects.length === 0 ? (
        <div className="text-center py-20 text-gray-400">
          暂无项目，点击"新建项目"开始
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {projects.map(p => (
            <div
              key={p.id}
              className="bg-white rounded-lg shadow p-4 cursor-pointer hover:shadow-md transition"
              onClick={() => navigate(`/projects/${p.id}`)}
            >
              <h3 className="font-medium truncate">{p.title || '无标题'}</h3>
              {p.douyin_url && <p className="text-xs text-gray-400 truncate mt-1">{p.douyin_url}</p>}
              <div className="flex items-center justify-between mt-3">
                <span className={`text-xs px-2 py-0.5 rounded ${
                  p.status === 'done' ? 'bg-green-100 text-green-700' :
                  p.status === 'failed' ? 'bg-red-100 text-red-700' :
                  'bg-yellow-100 text-yellow-700'
                }`}>
                  {statusLabel(p.status)}
                </span>
                <button
                  onClick={e => { e.stopPropagation(); remove(p.id) }}
                  className="text-xs text-red-500 hover:text-red-700"
                >
                  删除
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

function statusLabel(s: string) {
  const map: Record<string, string> = {
    draft: '草稿', extracting: '提取中', rewriting: '改写中',
    waiting_confirm: '待确认', generating: '生成中', done: '已完成', failed: '失败',
  }
  return map[s] || s
}
```

- [ ] **Step 3: Create `frontend/src/pages/ProjectWorkspace.tsx`**

```tsx
import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { api } from '../api/client'
import { useWebSocket } from '../hooks/useWebSocket'
import VideoPreview from '../components/VideoPreview'
import TranscriptEditor from '../components/TranscriptEditor'
import EngineConfig from '../components/EngineConfig'
import SubtitleConfig from '../components/SubtitleConfig'
import CoverConfig from '../components/CoverConfig'
import ProgressBar from '../components/ProgressBar'

export default function ProjectWorkspace() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [project, setProject] = useState<any>(null)
  const [transcript, setTranscript] = useState<any>(null)
  const [videos, setVideos] = useState<any[]>([])
  const [engineCfg, setEngineCfg] = useState<any>(null)
  const [subtitleCfg, setSubtitleCfg] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const { lastMessage } = useWebSocket(id)
  const [progress, setProgress] = useState<{ task?: string; progress?: number; message?: string }>({})

  useEffect(() => {
    if (!id) return
    Promise.all([
      api.getProject(id),
      api.getTranscript(id),
      api.listVideos(id),
      api.getEngineConfig(id),
      api.getSubtitleConfig(id),
    ]).then(([p, t, v, ec, sc]) => {
      setProject(p)
      setTranscript(t)
      setVideos(v)
      setEngineCfg(ec)
      setSubtitleCfg(sc)
    }).finally(() => setLoading(false))
  }, [id])

  useEffect(() => {
    if (lastMessage) {
      setProgress(lastMessage)
      if (lastMessage.type === 'done') {
        api.getProject(id!).then(setProject)
        api.listVideos(id!).then(setVideos)
      }
    }
  }, [lastMessage, id])

  const reloadProject = async () => {
    if (!id) return
    const p = await api.getProject(id)
    setProject(p)
  }

  if (loading || !project) return <div className="text-center py-10 text-gray-500">加载中...</div>

  return (
    <div>
      <div className="flex items-center gap-3 mb-6">
        <button onClick={() => navigate('/projects')} className="text-gray-400 hover:text-gray-600">&larr; 返回</button>
        <h1 className="text-xl font-bold">{project.title || '未命名项目'}</h1>
        <span className={`text-xs px-2 py-0.5 rounded ${
          project.status === 'done' ? 'bg-green-100 text-green-700' :
          project.status === 'failed' ? 'bg-red-100 text-red-700' :
          'bg-yellow-100 text-yellow-700'
        }`}>{statusLabel(project.status)}</span>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* 左栏: 视频预览 */}
        <div className="lg:col-span-1 space-y-4">
          <VideoPreview videos={videos} projectId={id!} />
        </div>

        {/* 中栏: 文案编辑 */}
        <div className="lg:col-span-1">
          <TranscriptEditor
            transcript={transcript}
            projectId={id!}
            projectStatus={project.status}
            onUpdate={setTranscript}
            onStatusChange={reloadProject}
          />
        </div>

        {/* 右栏: 配置面板 */}
        <div className="lg:col-span-1 space-y-4">
          <EngineConfig config={engineCfg} projectId={id!} onUpdate={setEngineCfg} />
          <SubtitleConfig config={subtitleCfg} projectId={id!} onUpdate={setSubtitleCfg} />
          <CoverConfig projectId={id!} />
          <GenerateButton projectId={id!} projectStatus={project.status} onProgress={setProgress} />
        </div>
      </div>

      {/* 进度条 */}
      {progress.message && (
        <div className="mt-6">
          <ProgressBar task={progress.task} progress={progress.progress} message={progress.message} />
        </div>
      )}
    </div>
  )
}

function GenerateButton({ projectId, projectStatus, onProgress }: any) {
  const [busy, setBusy] = useState(false)

  const handleGenerate = async () => {
    setBusy(true)
    try {
      await api.generate(projectId)
      onProgress({ message: '生成任务已启动...' })
    } catch (e: any) {
      onProgress({ message: `错误: ${e.message}` })
    } finally {
      setBusy(false)
    }
  }

  if (projectStatus !== 'waiting_confirm') return null

  return (
    <button
      onClick={handleGenerate}
      disabled={busy}
      className="w-full bg-green-600 text-white py-3 rounded-lg font-medium hover:bg-green-700 disabled:opacity-50"
    >
      {busy ? '启动中...' : '生成视频'}
    </button>
  )
}

function statusLabel(s: string) {
  const map: Record<string, string> = {
    draft: '草稿', extracting: '提取中', rewriting: '改写中',
    waiting_confirm: '待确认', generating: '生成中', done: '已完成', failed: '失败',
  }
  return map[s] || s
}
```

- [ ] **Step 4: Create `frontend/src/pages/Settings.tsx`**

```tsx
import { useEffect, useState } from 'react'
import { api } from '../api/client'

export default function Settings() {
  const [settings, setSettings] = useState<any>({})
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    api.getSettings().then(setSettings).catch(() => {})
  }, [])

  const save = async () => {
    await api.updateSettings(settings)
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  return (
    <div className="max-w-2xl">
      <h1 className="text-2xl font-bold mb-6">全局设置</h1>
      <div className="bg-white rounded-lg shadow p-6 space-y-4">
        <div>
          <label className="block text-sm font-medium mb-1">LLM 引擎</label>
          <select
            value={settings.llm_engine || 'openai'}
            onChange={e => setSettings({...settings, llm_engine: e.target.value})}
            className="w-full border rounded px-3 py-2 text-sm"
          >
            <option value="openai">OpenAI</option>
            <option value="ollama">Ollama（本地）</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">OpenAI API Key</label>
          <input
            type="password"
            value={settings.openai_api_key || ''}
            onChange={e => setSettings({...settings, openai_api_key: e.target.value})}
            className="w-full border rounded px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Ollama 地址</label>
          <input
            value={settings.ollama_base_url || ''}
            onChange={e => setSettings({...settings, ollama_base_url: e.target.value})}
            className="w-full border rounded px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">TTS 引擎</label>
          <select
            value={settings.tts_engine || 'edge'}
            onChange={e => setSettings({...settings, tts_engine: e.target.value})}
            className="w-full border rounded px-3 py-2 text-sm"
          >
            <option value="edge">Edge TTS（免费）</option>
            <option value="cosyvoice">CosyVoice（本地）</option>
          </select>
        </div>
        <button
          onClick={save}
          className="bg-blue-600 text-white px-6 py-2 rounded-lg text-sm hover:bg-blue-700"
        >
          {saved ? '已保存 ✓' : '保存设置'}
        </button>
      </div>
    </div>
  )
}
```

- [ ] **Step 5: Create `frontend/src/components/VideoPreview.tsx`**

```tsx
import { useRef } from 'react'
import { api } from '../api/client'

export default function VideoPreview({ videos, projectId }: { videos: any[]; projectId: string }) {
  const fileRef = useRef<HTMLInputElement>(null)
  const uploadVideo = videos.find(v => v.type === 'upload')
  const outputVideo = videos.find(v => v.type === 'output')

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    await api.uploadVideo(projectId, file)
    window.location.reload()
  }

  return (
    <div className="bg-white rounded-lg shadow p-4">
      <h3 className="font-medium text-sm mb-3">视频预览</h3>

      {outputVideo ? (
        <div className="space-y-2">
          <p className="text-xs text-green-600 font-medium">成品视频</p>
          <video src={`/${outputVideo.file_path}`} controls className="w-full rounded" />
        </div>
      ) : uploadVideo ? (
        <div className="space-y-2">
          <p className="text-xs text-gray-500">已上传视频</p>
          <video src={`/${uploadVideo.file_path}`} controls className="w-full rounded" />
        </div>
      ) : (
        <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
          <p className="text-sm text-gray-400 mb-2">上传你的视频</p>
          <p className="text-xs text-gray-300 mb-4">1-2 分钟，无需说话</p>
          <button
            onClick={() => fileRef.current?.click()}
            className="bg-blue-600 text-white px-4 py-2 rounded text-sm"
          >
            选择视频
          </button>
          <input ref={fileRef} type="file" accept="video/mp4,video/mov,video/avi,video/webm" onChange={handleUpload} className="hidden" />
        </div>
      )}
    </div>
  )
}
```

- [ ] **Step 6: Create `frontend/src/components/TranscriptEditor.tsx`**

```tsx
import { useState } from 'react'
import { api } from '../api/client'

interface Props {
  transcript: any
  projectId: string
  projectStatus: string
  onUpdate: (t: any) => void
  onStatusChange: () => void
}

export default function TranscriptEditor({ transcript, projectId, projectStatus, onUpdate, onStatusChange }: Props) {
  const [editText, setEditText] = useState('')
  const [busy, setBusy] = useState(false)

  const handleExtract = async () => {
    setBusy(true)
    try {
      await api.extract(projectId)
    } finally {
      setBusy(false)
    }
  }

  const handleRewrite = async () => {
    setBusy(true)
    try {
      await api.rewrite(projectId)
    } finally {
      setBusy(false)
    }
  }

  const handleConfirm = async () => {
    await api.updateTranscript(projectId, { edited_text: editText || transcript?.rewritten_text || '' })
    const t = await api.getTranscript(projectId)
    onUpdate(t)
    onStatusChange()
  }

  const isConfirming = projectStatus === 'waiting_confirm'
  const hasRewrite = transcript?.rewritten_text
  const hasOriginal = transcript?.original_text

  return (
    <div className="bg-white rounded-lg shadow p-4">
      <h3 className="font-medium text-sm mb-3">文案编辑</h3>
      <div className="space-y-3">
        {/* 原始文案 */}
        {hasOriginal && (
          <div>
            <p className="text-xs text-gray-400 mb-1">原始文案</p>
            <textarea className="w-full border rounded p-2 text-sm h-24 resize-none" value={transcript.original_text} readOnly />
          </div>
        )}

        {/* AI改写 */}
        {hasRewrite && (
          <div>
            <p className="text-xs text-gray-400 mb-1">AI 改写</p>
            <textarea
              className="w-full border rounded p-2 text-sm h-24 resize-none"
              value={editText || transcript.rewritten_text}
              onChange={e => setEditText(e.target.value)}
              readOnly={!isConfirming}
            />
          </div>
        )}

        {/* 操作按钮 */}
        <div className="flex gap-2 flex-wrap">
          {!hasOriginal && (
            <button
              onClick={handleExtract}
              disabled={busy}
              className="bg-gray-600 text-white px-3 py-1.5 rounded text-xs hover:bg-gray-700 disabled:opacity-50"
            >
              {busy ? '提取中...' : '提取文案'}
            </button>
          )}
          {hasOriginal && !hasRewrite && (
            <button
              onClick={handleRewrite}
              disabled={busy}
              className="bg-purple-600 text-white px-3 py-1.5 rounded text-xs hover:bg-purple-700 disabled:opacity-50"
            >
              {busy ? '改写中...' : 'AI 改写'}
            </button>
          )}
          {isConfirming && (
            <button
              onClick={handleConfirm}
              className="bg-green-600 text-white px-3 py-1.5 rounded text-xs hover:bg-green-700"
            >
              确认文案
            </button>
          )}
        </div>
      </div>
    </div>
  )
}
```

- [ ] **Step 7: Create `frontend/src/components/EngineConfig.tsx`**

```tsx
import { useState } from 'react'
import { api } from '../api/client'

export default function EngineConfig({ config, projectId, onUpdate }: any) {
  const [local, setLocal] = useState(config || {})
  const [saved, setSaved] = useState(false)

  const save = async () => {
    await api.updateEngineConfig(projectId, local)
    onUpdate(local)
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  return (
    <div className="bg-white rounded-lg shadow p-4">
      <h3 className="font-medium text-sm mb-3">引擎配置</h3>
      <div className="space-y-2 text-sm">
        {[
          { key: 'llm_engine', label: 'LLM', options: ['openai', 'ollama'] },
          { key: 'tts_engine', label: 'TTS', options: ['edge', 'cosyvoice'] },
          { key: 'lipsync_engine', label: '口型', options: ['wav2lip'] },
        ].map(item => (
          <div key={item.key} className="flex justify-between items-center">
            <span className="text-gray-500">{item.label}</span>
            <select
              value={local[item.key] || item.options[0]}
              onChange={e => setLocal({...local, [item.key]: e.target.value})}
              className="border rounded px-2 py-1 text-xs"
            >
              {item.options.map(o => <option key={o} value={o}>{o}</option>)}
            </select>
          </div>
        ))}
        <button onClick={save} className="text-blue-600 text-xs hover:underline mt-2">
          {saved ? '已保存 ✓' : '保存'}
        </button>
      </div>
    </div>
  )
}
```

- [ ] **Step 8: Create `frontend/src/components/SubtitleConfig.tsx`**

```tsx
import { useState } from 'react'
import { api } from '../api/client'

export default function SubtitleConfig({ config, projectId, onUpdate }: any) {
  const [local, setLocal] = useState(config || { enabled: true, font_size: 28, position: 'bottom', color: '#FFFFFF', stroke_color: '#000000' })
  const [saved, setSaved] = useState(false)

  const save = async () => {
    await api.updateSubtitleConfig(projectId, local)
    onUpdate(local)
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  return (
    <div className="bg-white rounded-lg shadow p-4">
      <h3 className="font-medium text-sm mb-3">字幕设置</h3>
      <div className="space-y-2 text-sm">
        <label className="flex items-center gap-2">
          <input type="checkbox" checked={local.enabled} onChange={e => setLocal({...local, enabled: e.target.checked})} />
          <span className="text-gray-500">启用字幕</span>
        </label>
        {local.enabled && (
          <>
            <div className="flex justify-between items-center">
              <span className="text-gray-500">字号</span>
              <input type="number" value={local.font_size} onChange={e => setLocal({...local, font_size: +e.target.value})} className="border rounded px-2 py-1 text-xs w-16" />
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-500">位置</span>
              <select value={local.position} onChange={e => setLocal({...local, position: e.target.value})} className="border rounded px-2 py-1 text-xs">
                <option value="bottom">底部</option>
                <option value="top">顶部</option>
              </select>
            </div>
          </>
        )}
        <button onClick={save} className="text-blue-600 text-xs hover:underline">{saved ? '已保存 ✓' : '保存'}</button>
      </div>
    </div>
  )
}
```

- [ ] **Step 9: Create `frontend/src/components/CoverConfig.tsx`**

```tsx
import { useState } from 'react'
import { api } from '../api/client'

export default function CoverConfig({ projectId }: { projectId: string }) {
  const [title, setTitle] = useState('')
  const [saved, setSaved] = useState(false)

  const save = async () => {
    await api.updateCoverConfig(projectId, { title_text: title, mode: 'template' })
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  return (
    <div className="bg-white rounded-lg shadow p-4">
      <h3 className="font-medium text-sm mb-3">封面设置</h3>
      <div className="space-y-2 text-sm">
        <input
          placeholder="封面标题（可选）"
          value={title}
          onChange={e => setTitle(e.target.value)}
          className="w-full border rounded px-2 py-1 text-sm"
        />
        <button onClick={save} className="text-blue-600 text-xs hover:underline">{saved ? '已保存 ✓' : '保存'}</button>
      </div>
    </div>
  )
}
```

- [ ] **Step 10: Create `frontend/src/components/ProgressBar.tsx`**

```tsx
export default function ProgressBar({ task, progress, message }: { task?: string; progress?: number; message?: string }) {
  const p = progress ?? 0
  const isError = message?.startsWith('错误')

  return (
    <div className="bg-white rounded-lg shadow p-4">
      <div className="flex justify-between items-center mb-2">
        <span className="text-sm font-medium">{task ? `[${task}]` : ''} {message}</span>
        <span className="text-xs text-gray-400">{p}%</span>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-2">
        <div
          className={`h-2 rounded-full transition-all duration-500 ${isError ? 'bg-red-500' : 'bg-blue-500'}`}
          style={{ width: `${p}%` }}
        />
      </div>
    </div>
  )
}
```

---

### Task 9: 系统设置 API + 模型下载脚本

**Files:**
- Modify: `backend/app/main.py`（添加 settings 路由）
- Create: `backend/app/api/settings_api.py`
- Create: `backend/scripts/download_models.py`

- [ ] **Step 1: Create `backend/app/api/settings_api.py`**

```python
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


@router.put("")
def update_settings(body: SettingsPayload):
    if body.openai_api_key:
        settings.openai_api_key = body.openai_api_key
    if body.claude_api_key:
        settings.claude_api_key = body.claude_api_key
    if body.ollama_base_url:
        settings.ollama_base_url = body.ollama_base_url
    if body.llm_engine:
        settings.llm_engine = body.llm_engine
    if body.tts_engine:
        settings.tts_engine = body.tts_engine
    return {"ok": True}


def mask_key(key: Optional[str]) -> Optional[str]:
    if not key:
        return None
    if len(key) <= 8:
        return "****"
    return key[:4] + "****" + key[-4:]
```

- [ ] **Step 2: Register settings router in `backend/app/main.py`**

Add line after existing imports and before `app.include_router(generation.router)`:

```python
from app.api import settings_api
# ...
app.include_router(settings_api.router)
```

- [ ] **Step 3: Create `backend/scripts/download_models.py`**

```python
"""首次启动时下载所需的 ML 模型权重"""

import os
import sys
import subprocess
import requests

STORAGE = os.environ.get("STORAGE_DIR", "/app/storage")
MODELS_DIR = f"{STORAGE}/models"


def download_file(url: str, dest: str):
    if os.path.exists(dest):
        print(f"[SKIP] {dest} already exists")
        return
    print(f"[DL] {url} -> {dest}")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    resp = requests.get(url, stream=True, timeout=300)
    resp.raise_for_status()
    with open(dest, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            f.write(chunk)
    print(f"[OK] {dest}")


def download_whisper():
    """Whisper 会在首次使用时自动下载，此处预拉取"""
    print("[Whisper] 预加载模型（首次 import 时会下载）")
    import whisper
    whisper.load_model("base", download_root=f"{MODELS_DIR}/whisper-base")
    print("[Whisper] 完成")


def download_wav2lip():
    repo_dir = f"{MODELS_DIR}/Wav2Lip"
    if not os.path.exists(repo_dir):
        print("[Wav2Lip] Cloning repo...")
        subprocess.run([
            "git", "clone", "https://github.com/Rudrabha/Wav2Lip.git", repo_dir
        ], check=True)
    ckpt = f"{repo_dir}/wav2lip_gan.pth"
    download_file(
        "https://github.com/Rudrabha/Wav2Lip/releases/download/v0.1/wav2lip_gan.pth",
        ckpt,
    )
    print("[Wav2Lip] 完成")


if __name__ == "__main__":
    task = sys.argv[1] if len(sys.argv) > 1 else "all"
    tasks = {
        "whisper": download_whisper,
        "wav2lip": download_wav2lip,
    }
    if task == "all":
        for fn in tasks.values():
            fn()
    elif task in tasks:
        tasks[task]()
    else:
        print(f"Unknown task: {task}, available: {list(tasks.keys())}")
```

---

### Task 10: 集成联调 + README

**Files:**
- Create: `README.md`

- [ ] **Step 1: Create `README.md`**

```markdown
# 抖音视频创作工具

输入抖音链接，自动提取文案 → AI 改写 → 口型同步视频生成。

## 快速开始

### 前置条件

- Docker & Docker Compose
- NVIDIA GPU + NVIDIA Container Toolkit（用于本地模型推理）
- 如使用 OpenAI：有效的 API Key

### 启动

```bash
# 1. 配置
cp .env.example .env
# 编辑 .env 填入 OpenAI API Key 等

# 2. 构建并启动
docker-compose up -d

# 3. 打开浏览器
# http://localhost:3000
```

### 使用流程

1. 创建项目，粘贴抖音链接
2. 点击"提取文案"自动识别语音
3. 点击"AI 改写"生成优化文案
4. 编辑确认文案
5. 上传 1-2 分钟不说话的视频
6. 配置字幕、封面
7. 点击"生成视频"

## 配置

| 变量 | 说明 | 默认值 |
|------|------|--------|
| LLM_ENGINE | LLM 引擎: openai/ollama | openai |
| OPENAI_API_KEY | OpenAI API Key | - |
| OLLAMA_BASE_URL | Ollama 服务地址 | http://localhost:11434 |
| TTS_ENGINE | TTS 引擎: edge/cosyvoice | edge |
| LIPSYNC_ENGINE | 口型同步引擎 | wav2lip |

## 迁移

```bash
# 旧机器
docker-compose stop
tar -czf backup.tar.gz storage/ .env

# 新机器
# 安装 Docker + NVIDIA Container Toolkit
tar -xzf backup.tar.gz
docker-compose up -d
```

## 项目结构

```
backend/          FastAPI 后端
frontend/         React 前端
storage/          数据持久化（上传、下载、输出、模型）
docker-compose.yml  Docker 编排
```

## 引擎扩展

在 `backend/app/plugins/` 下按抽象基类实现新引擎，然后在 `registry.py` 中注册即可。
```

---

### Self-Review

1. **Spec 覆盖检查:**
   - ✅ 抖音链接解析 → Task 6 (task_extract 中 yt-dlp + Whisper)
   - ✅ AI 文案改写 → Task 6 (task_rewrite)
   - ✅ 用户上传视频 → Task 3 (videos.py API) + Task 8 (VideoPreview)
   - ✅ 口型同步 → Task 5 (Wav2Lip plugin) + Task 6 (task_full)
   - ✅ 字幕叠加 → Task 6 (_generate_srt + FFmpeg subtitles filter)
   - ✅ 封面设置 → Task 3 (cover_config API) + Task 8 (CoverConfig)
   - ✅ 引擎可配置 → Task 5 (registry plugin system)
   - ✅ Docker 部署 → Task 1 (docker-compose.yml)
   - ✅ 迁移方案 → README 中有迁移命令
   - ✅ WebSocket 进度 → Task 4 (ws.py) + Task 7 (useWebSocket)
   - ✅ SQLite 数据模型 → Task 2 (tables.py)

2. **占位符扫描:** 所有代码均完整实现，无 TBD/TODO/占位符。

3. **类型一致性检查:** 所有引用的类型、字段名、API 路径在整个计划中保持一致。

4. **范围检查:** 聚焦于单个应用，未超出 spec 范围。
