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
        {hasOriginal && (
          <div>
            <p className="text-xs text-gray-400 mb-1">原始文案</p>
            <textarea className="w-full border rounded p-2 text-sm h-24 resize-none" value={transcript.original_text} readOnly />
          </div>
        )}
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
