# 抖音视频创作工具 — 架构设计文档

**日期**: 2026-05-08
**状态**: 草稿

## 1. 概述

将抖音视频链接转化为重新创作的口型同步视频的工具。核心流程：解析抖音文案 → AI 改写 → 用户上传无声视频 → 生成口型同步 + 语音 + 字幕 + 封面的完整视频。

## 2. 核心约束

- **部署方式**: 本地部署，Docker 容器化
- **GPU**: 利用 NVIDIA GPU（最低 6GB VRAM，推荐 12GB）
- **LLM**: 可配置（OpenAI / Claude / Ollama 本地模型）
- **数据存储**: SQLite + 本地文件系统，迁移只需拷贝数据目录
- **形式**: Web UI（React SPA + FastAPI 后端）

## 3. 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                        Docker Host                           │
│  ┌──────────┐                 ┌──────────────────────────┐  │
│  │  Nginx   │    reverse_proxy│    Backend (FastAPI)     │  │
│  │ (Frontend│◄───────────────►│  ┌────────────────────┐ │  │
│  │  SPA)    │   :3000   :8000 │  │  API Layer         │ │  │
│  └──────────┘                 │  ├────────────────────┤ │  │
│                               │  │  Task Queue         │ │  │
│                               │  ├────────────────────┤ │  │
│                               │  │  Pipeline Orchestr.│ │  │
│                               │  ├────────────────────┤ │  │
│                               │  │  Plugins:          │ │  │
│                               │  │  ASR/LLM/TTS/LipSync│ │  │
│                               │  └────────────────────┘ │  │
│                               └──────────────────────────┘  │
│                                        │                     │
│                               ┌────────▼─────────┐          │
│                               │   Storage Volume   │          │
│                               │  storage/          │          │
│                               │  ├─ uploads/       │          │
│                               │  ├─ downloads/     │          │
│                               │  ├─ audio/         │          │
│                               │  ├─ output/        │          │
│                               │  ├─ covers/        │          │
│                               │  └─ db/app.db      │          │
│                               └────────────────────┘          │
└─────────────────────────────────────────────────────────────┘
```

### 技术栈

| 层 | 技术 | 选型理由 |
|----|------|----------|
| 前端 | Vite + React 18 + Tailwind CSS | 轻量、HMR 快、构建小 |
| 后端 | Python 3.11 + FastAPI | 异步原生、自动 API 文档、Python ML 生态 |
| 数据库 | SQLite + SQLAlchemy | 零配置部署，单文件迁移 |
| 任务队列 | asyncio Queue + 后台 Worker | 单机单用户不需要 Redis/Celery |
| 视频处理 | FFmpeg + OpenCV | 行业标准 |
| GPU | PyTorch + CUDA 12.x | ML 模型支撑 |
| 容器化 | Docker + Docker Compose | 环境隔离、一键部署 |

## 4. 数据模型

### 实体关系

```
Project (1) ──▶ (N) ProjectVideo
Project (1) ──▶ (1) Transcript
Project (1) ──▶ (1) SubtitleConfig
Project (1) ──▶ (1) CoverConfig
Project (1) ──▶ (1) EngineConfig
```

### Project

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| title | str | 项目标题 |
| douyin_url | str? | 抖音链接 |
| status | enum | draft / extracting / rewriting / waiting_confirm / generating / done / failed |
| created_at | datetime | |
| updated_at | datetime | |

- draft: 初始状态
- extracting: 正在提取文案
- rewriting: AI 正在改写
- waiting_confirm: 等待用户确认文案
- generating: 正在 Pipeline 生成视频
- done: 完成
- failed: 失败

### ProjectVideo

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | |
| project_id | FK | |
| type | enum | source / upload / audio / output |
| file_path | str | 文件相对路径 |
| duration | float | 秒 |
| status | enum | pending / processing / done / failed |

### Transcript

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | |
| project_id | FK | 唯一 |
| original_text | text | Whisper 识别原文 |
| rewritten_text | text | AI 改写后 |
| edited_text | text | 用户最终确认文案 |
| status | enum | raw / rewritten / confirmed |

### SubtitleConfig

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| id | UUID | | |
| project_id | FK | 唯一 | |
| enabled | bool | true | |
| font_size | int | 28 | |
| position | enum | bottom | top / bottom |
| color | str | #FFFFFF | |
| stroke_color | str | #000000 | 描边颜色 |

### CoverConfig

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| id | UUID | | |
| project_id | FK | 唯一 | |
| mode | enum | template | template / ai_generated |
| title_text | str | | 封面标题 |
| template_id | str | | 模板标识 |

### EngineConfig

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| project_id | FK | 唯一 | |
| asr_engine | enum | whisper | |
| llm_engine | enum | openai | openai / claude / ollama |
| tts_engine | enum | edge | cosyvoice / edge / elevenlabs |
| lipsync_engine | enum | wav2lip | wav2lip / musetalk |

## 5. API 设计

### RESTful API

```
项目管理
  POST   /api/projects                      # 创建项目
  GET    /api/projects                      # 列表（分页）
  GET    /api/projects/:id                  # 详情
  DELETE /api/projects/:id                  # 删除

视频上传
  POST   /api/projects/:id/upload           # 上传用户视频（multipart）

文案
  GET    /api/projects/:id/transcript       # 获取文案
  PUT    /api/projects/:id/transcript       # 手动编辑文案
  POST   /api/projects/:id/extract          # 触发文案提取（异步）
  POST   /api/projects/:id/rewrite          # 触发 AI 改写（异步）

配置
  GET    /api/projects/:id/config           # 获取引擎配置
  PUT    /api/projects/:id/config           # 更新引擎配置
  GET    /api/projects/:id/subtitle         # 获取字幕配置
  PUT    /api/projects/:id/subtitle         # 更新字幕配置
  GET    /api/projects/:id/cover            # 获取封面配置
  PUT    /api/projects/:id/cover            # 更新封面配置
  POST   /api/projects/:id/cover/generate   # AI 生成封面

生成
  POST   /api/projects/:id/generate         # 启动最终生成（异步）
  GET    /api/projects/:id/status           # 查询生成进度

系统
  GET    /api/settings                      # 全局设置
  PUT    /api/settings                      # 更新全局设置（API Key 等）
```

### WebSocket

```
WS /api/ws/projects/:id/status

推送消息格式:
{
  "type": "progress" | "task_done" | "task_failed" | "done" | "error",
  "task": "extract" | "rewrite" | "tts" | "lipsync" | "package",
  "progress": 0-100,        // type=progress 时
  "message": "string",
  "timestamp": "ISO8601"
}
```

### 状态流转

```
draft ──▶ extracting ──▶ rewriting ──▶ waiting_confirm ──▶ generating ──▶ done
                    ↘ failed            ↑                     ↘ failed
                          failed       edit_text                  failed
```

## 6. 核心 Pipeline

### 任务链

```
ExtractTask → RewriteTask → [等待用户] → TTSTask → LipSyncTask → PackageTask
```

### 各 Task 职责

| Task | 输入 | 输出 | 依赖 |
|------|------|------|------|
| Extract | douyin_url | original_text | FFmpeg + yt-dlp + Whisper |
| Rewrite | original_text | rewritten_text | LLM API/本地模型 |
| TTS | edited_text | audio.wav | TTS 引擎 |
| LipSync | audio.wav + user_video.mp4 | sync_video.mp4 | Wav2Lip/MuseTalk |
| Package | sync_video.mp4 + subtitles + cover | final_output.mp4 | FFmpeg |

### 断点续传

- 每个 Task 执行前检查产出物是否已存在（文件 + 数据库记录）
- 如果存在则跳过，实现天然幂等
- 每次 Pipeline 从头执行，已完成的 Task 秒过

### 文案确认流程

1. `POST /extract` → ExtractTask 异步执行 → status 变为 `rewriting`
2. `POST /rewrite` → RewriteTask 异步执行 → status 变为 `waiting_confirm`
3. 用户在前端查看改写结果，可手动编辑
4. `PUT /transcript` 提交最终文案 → status 变为 `rewriting` 后再切到 `waiting_confirm`
5. `POST /generate` → 从 waiting_confirm 进入 generating，执行后续 Pipeline

> 第 3-4 步用户也可以选择跳过，直接用 rewritten_text 继续。

## 7. 插件化引擎

### 抽象接口

```python
# plugins/asr/__init__.py
class ASREngine(ABC):
    @abstractmethod
    async def transcribe(self, audio_path: str, lang: str = "zh") -> str:
        ...

# plugins/llm/__init__.py
class LLMEngine(ABC):
    @abstractmethod
    async def rewrite(self, text: str, style_prompt: str = "") -> str:
        ...

# plugins/tts/__init__.py
class TTSEngine(ABC):
    @abstractmethod
    async def synthesize(self, text: str, output_path: str) -> str:
        """返回音频文件路径"""
        ...

# plugins/lipsync/__init__.py
class LipSyncEngine(ABC):
    @abstractmethod
    async def sync(self, video_path: str, audio_path: str, output_path: str) -> str:
        """返回口型同步后的视频路径"""
        ...
```

### 引擎注册

```python
# plugins/registry.py
_engines: dict[str, dict[str, type]] = {
    "asr": {"whisper": WhisperASR},
    "llm": {"openai": OpenAILLM, "claude": ClaudeLLM, "ollama": OllamaLLM},
    "tts": {"cosyvoice": CosyVoiceTTS, "edge": EdgeTTS, "elevenlabs": ElevenLabsTTS},
    "lipsync": {"wav2lip": Wav2Lip, "musetalk": MuseTalk},
}

def get_engine(category: str, name: str, config: dict) -> BaseEngine:
    return _engines[category][name](**config)
```

## 8. 前端页面设计

### 路由

| 路径 | 页面 | 说明 |
|------|------|------|
| `/` | 重定向 | → /projects |
| `/projects` | 项目列表 | 卡片式展示所有项目 |
| `/projects/:id` | 项目工作台 | 核心操作页面 |
| `/settings` | 全局设置 | API Keys、默认引擎等 |

### 项目工作台布局

```
┌─────────────────────────────────────────────────────┐
│  ← 返回  [项目名称]  [状态标签]        [删除]       │
├───────────────────┬─────────────────┬───────────────┤
│                   │                 │  ▶ 引擎配置    │
│  视频预览区        │  文案编辑区      │  ASR: Whisper  │
│                   │                 │  LLM: OpenAI   │
│  [当前阶段视频]    │  ┌─原始文案────┐│  TTS: Edge     │
│                   │  │[可编辑]      ││  LipSync:Wav2Lip│
│  各阶段切换:       │  └─────────────┘│               │
│  ● 原视频 (上传)   │  ┌─AI改写──────┐│  ▶ 字幕设置    │
│  ○ 口型同步中      │  │[可编辑]      ││  [开关] [样式] │
│  ○ 成品           │  └─────────────┘│               │
│                   │                 │  ▶ 封面设置    │
│                   │  [提取] [改写]   │  [模板选择]     │
│                   │  [确认文案]      │               │
│                   │                 │  ┌───────────┐│
│                   │                 │  │ 生成视频   ││
│                   │                 │  └───────────┘│
├───────────────────┴─────────────────┴───────────────┤
│  进度条 (生成时显示) [████████░░░░] 72% TTS生成中...│
└─────────────────────────────────────────────────────┘
```

## 9. 部署方案

### Docker Compose

```yaml
services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    volumes:
      - storage_data:/app/storage
      - model_cache:/app/models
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

volumes:
  storage_data:
  model_cache:
```

### 项目目录结构

```
douyin-video-creator/
├── frontend/
│   ├── src/
│   │   ├── components/        # UI 组件
│   │   ├── pages/             # 路由页面
│   │   ├── hooks/             # 自定义 hooks
│   │   ├── api/               # API 调用封装
│   │   └── types/             # TypeScript 类型
│   ├── Dockerfile
│   └── package.json
├── backend/
│   ├── app/
│   │   ├── api/               # 路由 + WebSocket
│   │   ├── models/            # SQLAlchemy 模型
│   │   ├── pipeline/          # Task 编排
│   │   ├── plugins/           # 引擎插件
│   │   │   ├── asr/
│   │   │   ├── llm/
│   │   │   ├── tts/
│   │   │   └── lipsync/
│   │   ├── worker/            # 后台 Worker
│   │   └── settings.py        # 全局配置
│   ├── scripts/               # 模型下载脚本
│   ├── Dockerfile
│   └── requirements.txt
├── storage/                   # 数据持久化（Docker Volume）
│   ├── uploads/
│   ├── downloads/
│   ├── audio/
│   ├── output/
│   ├── covers/
│   └── db/
├── docker-compose.yml
├── .env.example
└── README.md
```

### 模型管理策略

| 模型 | 大小 | 下载策略 |
|------|------|----------|
| Whisper (base/small) | 150MB / 500MB | 首次 ASR 任务自动下载 |
| Wav2Lip | ~200MB | 首次 LipSync 任务自动下载 |
| CosyVoice | ~2-3GB | 仅在配置为 cosyvoice 时下载 |
| MuseTalk | ~1GB | 仅在配置为 musetalk 时下载 |

所有模型缓存到 `storage/models/` 目录（Docker Volume 持久化），避免每次启动重复下载。

### 迁移流程

```
旧机器:
  1. docker-compose stop
  2. tar -czf project-backup.tar.gz storage/ .env

新机器:
  1. 安装 Docker + NVIDIA Container Toolkit
  2. 拷贝 project-backup.tar.gz 到新机器
  3. tar -xzf project-backup.tar.gz
  4. docker-compose up -d
  5. 完成
```

## 10. 安全注意事项

- API Keys（OpenAI、Claude、ElevenLabs）存储在 `.env` 文件中，不提交到版本控制
- Docker 容器以非 root 用户运行
- 用户上传视频临时存储，项目删除时一并清理
- 所有处理在本地完成，无数据外泄（除配置的 LLM API 调用外）
- `.env.example` 提供模板，实际 `.env` 加入 `.gitignore`

## 11. 未来扩展方向（v2）

- 视频翻译 + 多语言口型同步
- 多人视频（对话场景）
- 声音克隆（上传音频样本训练音色）
- 批量生产（批量链接处理）
- 模板市场（预设文案风格、视频模板、封面模板）

## 12. 可行性评估

| 环节 | 可行性 | 风险等级 | 说明 |
|------|--------|----------|------|
| 抖音视频下载 | ✅ 可行 | 🟡 中 | yt-dlp 需维护，抖音反爬可能失效 |
| Whisper 文案提取 | ✅ 成熟 | 🟢 低 | 本地运行稳定，中文准确率高 |
| AI 文案改写 | ✅ 成熟 | 🟢 低 | LLM API 调用 |
| TTS 语音生成 | ✅ 成熟 | 🟢 低 | Edge TTS 免费，CosyVoice 本地 |
| Wav2Lip 口型同步 | ✅ 可行 | 🟡 中 | 需要 GPU，效果受视频质量影响 |
| 字幕叠加 | ✅ 成熟 | 🟢 低 | FFmpeg 即可 |
| 封面生成 | ✅ 成熟 | 🟢 低 | 模板或 AI 生成 |

**总体可行性：高。** 核心模块已有成熟的开源方案和商业 API，主要工作在于系统集成和 UI 开发。
