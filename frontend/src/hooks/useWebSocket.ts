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
