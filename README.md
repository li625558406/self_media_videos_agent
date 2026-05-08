# 抖音视频创作工具

输入抖音链接，自动提取文案 → AI 改写 → 口型同步视频生成。

## 快速开始

### 前置条件

- Docker & Docker Compose
- NVIDIA GPU + [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html)（用于本地模型推理）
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

1. **创建项目** — 粘贴抖音链接或输入标题
2. **提取文案** — 自动下载视频并语音识别
3. **AI 改写** — 智能优化文案，保持口播风格
4. **确认文案** — 手动编辑或直接确认
5. **上传视频** — 上传 1-2 分钟不说话的视频
6. **配置字幕/封面** — 自定义样式
7. **生成视频** — 一键生成口型同步成品

### 本地启动（无 Docker）

```bash
# 1. 后端
cd backend
pip install -r requirements.txt
# 确保已安装 ffmpeg（系统路径可用）
python -m uvicorn app.main:app --reload --port 8000

# 2. 前端（新终端）
cd frontend
npm install
npm run dev

# 3. 打开浏览器 http://localhost:5173
# 前端开发服务器已配置代理到 :8000
```

> 注意：本地启动时，`STORAGE_DIR` 默认为 `/app/storage`。如在 Windows 上运行，请在 `.env` 中设置 `STORAGE_DIR=./storage`，或将 `backend/.env` 中的路径改为本地绝对路径。

## 配置

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `LLM_ENGINE` | LLM 引擎: `openai` / `ollama` | `openai` |
| `OPENAI_API_KEY` | OpenAI API Key | - |
| `OPENAI_BASE_URL` | OpenAI 兼容 API 地址 | `https://api.openai.com/v1` |
| `CLAUDE_API_KEY` | Claude API Key | - |
| `OLLAMA_BASE_URL` | Ollama 服务地址 | `http://localhost:11434` |
| `TTS_ENGINE` | TTS 引擎: `edge` / `cosyvoice` | `edge` |
| `ASR_ENGINE` | 语音识别引擎 | `whisper` |
| `LIPSYNC_ENGINE` | 口型同步引擎 | `wav2lip` |
| `STORAGE_DIR` | 数据存储目录 | `/app/storage` |

## 架构

```
frontend/          React SPA (Vite + Tailwind CSS)
backend/           FastAPI + SQLite + Pipeline
storage/           数据持久化（上传、下载、输出、模型权重）
docker-compose.yml Docker Compose 编排
```

### Pipeline 流程

```
抖音链接 → 下载视频 → Whisper ASR → 原始文案
                                         ↓
                                   AI 改写文案
                                         ↓
                                  用户确认/编辑
                                         ↓
                                  TTS 生成语音
                                         ↓
                                  口型同步 (Wav2Lip)
                                         ↓
                                  叠加字幕 + 封面
                                         ↓
                                  成品视频输出
```

### 引擎可插拔

所有引擎通过统一接口解耦，可在设置中切换：

- **ASR**: Whisper（本地）
- **LLM**: OpenAI / Ollama（本地）
- **TTS**: Edge TTS（免费）/ CosyVoice（本地）
- **LipSync**: Wav2Lip（本地）

在 `backend/app/plugins/` 下实现抽象基类即可扩展新引擎。

## 迁移

```bash
# 旧机器 — 打包数据
docker-compose stop
tar -czf backup.tar.gz storage/ .env

# 新机器 — 恢复
# 1. 安装 Docker + NVIDIA Container Toolkit
# 2. 拷贝 backup.tar.gz 到新机器
tar -xzf backup.tar.gz
# 3. 启动
docker-compose up -d
```

## 项目结构

```
douyin-video-creator/
├── frontend/                # React 前端
│   ├── src/
│   │   ├── api/             # API 客户端
│   │   ├── components/      # UI 组件
│   │   ├── hooks/           # React Hooks
│   │   └── pages/           # 路由页面
│   └── Dockerfile
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── api/             # API 路由
│   │   ├── models/          # 数据模型
│   │   ├── pipeline/        # 任务编排
│   │   ├── plugins/         # 引擎插件
│   │   └── worker/          # 后台 Worker
│   ├── scripts/             # 工具脚本
│   └── Dockerfile
├── storage/                 # 数据持久化
├── docker-compose.yml
└── .env.example
```

## 开发

```bash
# 后端（需要本地 Python 环境）
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 前端
cd frontend
npm install
npm run dev
```

## License

MIT
