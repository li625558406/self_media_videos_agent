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
