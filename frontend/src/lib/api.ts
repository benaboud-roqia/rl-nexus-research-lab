const json = async (path: string, init?: RequestInit) => {
  const res = await fetch(path, init)
  if (!res.ok) throw new Error(await res.text())
  const type = res.headers.get('content-type') || ''
  if (type.includes('application/json')) return res.json()
  return res.text()
}

export const api = {
  health: () => json('/api/health'),
  dashboard: () => json('/api/dashboard'),
  hardware: () => json('/api/hardware'),
  results: () => json('/api/results'),
  algorithms: () => json('/api/algorithms'),
  checkpoints: () => json('/api/checkpoints'),
  labStatus: () => json('/api/lab/status'),
  prepareLab: (seed = 7) => json(`/api/lab/prepare?seed=${seed}`, { method: 'POST' }),
  startTrain: (body: Record<string, unknown>) =>
    json('/api/train/start', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    }),
  pause: (id: string) => json(`/api/train/${id}/pause`, { method: 'POST' }),
  resume: (id: string) => json(`/api/train/${id}/resume`, { method: 'POST' }),
  stop: (id: string) => json(`/api/train/${id}/stop`, { method: 'POST' }),
  status: (id: string) => json(`/api/train/${id}`),
  replay: (project: string, seed = 100000, policy = 'fixed') =>
    json(`/api/replay/${project}?seed=${seed}&policy=${encodeURIComponent(policy)}`),
  startEnv: (body: Record<string, unknown>) =>
    json('/api/env/start', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    }),
  stepEnv: (id: string, action?: unknown) =>
    json(`/api/env/${id}/step`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: action ?? null }),
    }),
  resetEnv: (id: string, seed?: number) =>
    json(`/api/env/${id}/reset`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ seed: seed ?? null }),
    }),
  predictReason: (body: Record<string, unknown>) =>
    json('/api/reasoning/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    }),
  nexa: (message: string, language: string) =>
    json('/api/nexa/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, language }),
    }),
  importIomt: async (file: File, threshold: number) => {
    const data = new FormData()
    data.append('file', file)
    const res = await fetch(`/api/iomt/import?threshold=${threshold}`, {
      method: 'POST',
      body: data,
    })
    if (!res.ok) throw new Error(await res.text())
    return res.json()
  },
  sourceList: () => json('/api/source'),
  sourceFile: (path: string) => json(`/api/source/file?path=${encodeURIComponent(path)}`),
}

export function download(path: string) {
  window.open(path, '_blank')
}
