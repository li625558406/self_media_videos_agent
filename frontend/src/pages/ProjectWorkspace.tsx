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
        {/* Left: Video Preview */}
        <div className="lg:col-span-1 space-y-4">
          <VideoPreview videos={videos} projectId={id!} />
        </div>

        {/* Center: Transcript Editor */}
        <div className="lg:col-span-1">
          <TranscriptEditor
            transcript={transcript}
            projectId={id!}
            projectStatus={project.status}
            onUpdate={setTranscript}
            onStatusChange={reloadProject}
          />
        </div>

        {/* Right: Config Panel */}
        <div className="lg:col-span-1 space-y-4">
          <EngineConfig config={engineCfg} projectId={id!} onUpdate={setEngineCfg} />
          <SubtitleConfig config={subtitleCfg} projectId={id!} onUpdate={setSubtitleCfg} />
          <CoverConfig projectId={id!} />
          <GenerateButton projectId={id!} projectStatus={project.status} onProgress={setProgress} />
        </div>
      </div>

      {/* Progress */}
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
