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
