import { useState, useEffect, useCallback } from 'react'
import { api } from '../api/client'

export function useProjects() {
  const [projects, setProjects] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  const load = useCallback(async () => {
    try {
      const data = await api.listProjects()
      setProjects(data)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { load() }, [load])

  const create = useCallback(async (data: { title?: string; douyin_url?: string }) => {
    const p = await api.createProject(data)
    setProjects(prev => [p, ...prev])
    return p
  }, [])

  const remove = useCallback(async (id: string) => {
    await api.deleteProject(id)
    setProjects(prev => prev.filter(p => p.id !== id))
  }, [])

  return { projects, loading, create, remove, refresh: load }
}
