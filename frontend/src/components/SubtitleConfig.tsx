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
