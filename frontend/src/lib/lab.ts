import { useEffect, useRef, useState } from 'react'
import { api } from './api'
import { useLab } from '../store'

export function useLabEnv<T extends { done?: boolean }>(
  project: string,
  policy: string,
  seed: number,
  running: boolean,
  intervalMs: number,
  action?: unknown,
) {
  const { backendOnline } = useLab()
  const [frames, setFrames] = useState<T[]>([])
  const [error, setError] = useState('')
  const [session, setSession] = useState<string | null>(null)
  const actionRef = useRef(action)
  actionRef.current = action

  useEffect(() => {
    if (!backendOnline) {
      setError('Start the Python backend on port 8000 to run the original environment.')
      setSession(null)
      return
    }
    let cancelled = false
    setFrames([])
    setError('')
    setSession(null)
    const start = () =>
      api
        .startEnv({
          project,
          seed,
          policy: policy === 'manual' ? 'manual' : policy === 'fixed' ? 'fixed' : policy,
          algorithm: policy === 'manual' || policy === 'fixed' ? undefined : policy,
        })
        .then((res) => {
          if (!cancelled) {
            setError('')
            setSession(res.id)
          }
        })
        .catch((err) => {
          if (!cancelled) setError(String(err))
        })
    start()
    const retry = window.setInterval(() => {
      setSession((current) => {
        if (!cancelled && !current) start()
        return current
      })
    }, 4000)
    return () => {
      cancelled = true
      window.clearInterval(retry)
    }
  }, [backendOnline, project, policy, seed])

  useEffect(() => {
    if (!session || !running) return
    const id = window.setInterval(() => {
      api
        .stepEnv(session, policy === 'manual' ? actionRef.current : undefined)
        .then((frame) => setFrames((prev) => [...prev.slice(-80), frame as T]))
        .catch((err) => setError(String(err)))
    }, intervalMs)
    return () => window.clearInterval(id)
  }, [session, running, policy, intervalMs])

  const reset = async (nextSeed = seed) => {
    if (!session) return
    await api.resetEnv(session, nextSeed)
    setFrames([])
  }

  return { frames, error, session, reset, last: frames.at(-1) }
}
