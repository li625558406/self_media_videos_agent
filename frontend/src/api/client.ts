const BASE = '/api'

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: res.statusText }))
    throw new Error(err.detail || err.error || 'Request failed')
  }
  return res.json()
}

export const api = {
  // Projects
  listProjects: () => request<any[]>('/projects'),
  getProject: (id: string) => request<any>(`/projects/${id}`),
  createProject: (data: { title?: string; douyin_url?: string }) =>
    request<any>('/projects', { method: 'POST', body: JSON.stringify(data) }),
  deleteProject: (id: string) =>
    request<any>(`/projects/${id}`, { method: 'DELETE' }),

  // Transcript
  getTranscript: (pid: string) => request<any>(`/projects/${pid}/transcript`),
  updateTranscript: (pid: string, data: { edited_text: string }) =>
    request<any>(`/projects/${pid}/transcript`, { method: 'PUT', body: JSON.stringify(data) }),

  // Videos
  uploadVideo: async (pid: string, file: File) => {
    const form = new FormData()
    form.append('file', file)
    const res = await fetch(`${BASE}/projects/${pid}/videos/upload`, { method: 'POST', body: form })
    if (!res.ok) throw new Error('Upload failed')
    return res.json()
  },
  listVideos: (pid: string) => request<any[]>(`/projects/${pid}/videos`),

  // Config
  getEngineConfig: (pid: string) => request<any>(`/projects/${pid}/config/engine`),
  updateEngineConfig: (pid: string, data: any) =>
    request<any>(`/projects/${pid}/config/engine`, { method: 'PUT', body: JSON.stringify(data) }),
  getSubtitleConfig: (pid: string) => request<any>(`/projects/${pid}/config/subtitle`),
  updateSubtitleConfig: (pid: string, data: any) =>
    request<any>(`/projects/${pid}/config/subtitle`, { method: 'PUT', body: JSON.stringify(data) }),
  getCoverConfig: (pid: string) => request<any>(`/projects/${pid}/config/cover`),
  updateCoverConfig: (pid: string, data: any) =>
    request<any>(`/projects/${pid}/config/cover`, { method: 'PUT', body: JSON.stringify(data) }),

  // Generation
  extract: (pid: string) => request<any>(`/projects/${pid}/extract`, { method: 'POST' }),
  rewrite: (pid: string) => request<any>(`/projects/${pid}/rewrite`, { method: 'POST' }),
  generate: (pid: string) => request<any>(`/projects/${pid}/generate`, { method: 'POST' }),
  getStatus: (pid: string) => request<any>(`/projects/${pid}/status`),

  // Settings
  getSettings: () => request<any>('/settings'),
  updateSettings: (data: any) =>
    request<any>('/settings', { method: 'PUT', body: JSON.stringify(data) }),
}
