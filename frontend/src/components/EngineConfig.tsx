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
