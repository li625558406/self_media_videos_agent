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
