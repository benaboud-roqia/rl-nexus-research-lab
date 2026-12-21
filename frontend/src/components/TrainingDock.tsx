import { useEffect, useMemo, useState } from 'react'
import { api } from '../lib/api'
import { useLab } from '../store'
import { Chart } from './Chart'

const PARAMS: Record<string, string[]> = {
  DQN: ['learning_rate', 'gamma', 'epsilon', 'batch_size', 'buffer_size', 'timesteps', 'seed', 'target_update_interval'],
  DoubleDQN: ['learning_rate', 'gamma', 'epsilon', 'batch_size', 'buffer_size', 'timesteps', 'seed', 'target_update_interval'],
  PPO: ['learning_rate', 'gamma', 'batch_size', 'timesteps', 'seed', 'clip_range', 'ent_coef'],
  SAC: ['learning_rate', 'gamma', 'batch_size', 'buffer_size', 'timesteps', 'seed', 'ent_coef'],
  GRPO: ['learning_rate', 'timesteps', 'seed', 'clip_range'],
  PPO_REASON: ['learning_rate', 'timesteps', 'seed', 'clip_range'],
  continued_SFT: ['learning_rate', 'timesteps', 'seed'],
  IQL: ['learning_rate', 'gamma', 'epsilon', 'timesteps', 'seed'],
}

export function TrainingDock({
  project,
  algorithms,
}: {
  project: string
  algorithms: string[]
}) {
  const { backendOnline } = useLab()
  const [algorithm, setAlgorithm] = useState(algorithms[0])
  const [cfg, setCfg] = useState({
    learning_rate: project === 'agents' ? 0.08 : 0.001,
    gamma: project === 'agents' ? 0.9 : 0.99,
    epsilon: 0.5,
    batch_size: 64,
    buffer_size: 30000,
    timesteps: project === 'reasoning' ? 200 : project === 'agents' ? 1500 : 8192,
    seed: 7,
    clip_range: 0.2,
    ent_coef: 0,
    target_update_interval: 256,
  })
  const [session, setSession] = useState<string | null>(null)
  const [status, setStatus] = useState('idle')
  const [points, setPoints] = useState<{ x: number; y: number }[]>([])
  const [message, setMessage] = useState('')

  const keys = PARAMS[algorithm] ?? PARAMS.PPO

  useEffect(() => {
    if (!session) return
    const proto = location.protocol === 'https:' ? 'wss' : 'ws'
    const ws = new WebSocket(`${proto}://${location.host}/ws/training/${session}`)
    ws.onmessage = (ev) => {
      const data = JSON.parse(ev.data)
      if (data.event === 'status') setStatus(data.status)
      const y = data.reward ?? data.mean_reward ?? data.return ?? data.loss ?? data.policy_loss
      const x = data.step ?? data.episode
      if (typeof y === 'number' && typeof x === 'number') {
        setPoints((p) => [...p.slice(-200), { x, y }])
      }
      if (data.event === 'eval') setMessage(JSON.stringify(data.scores))
    }
    return () => ws.close()
  }, [session])

  const chart = useMemo(
    () => [{ x: points.map((p) => p.x), y: points.map((p) => p.y), type: 'scatter', mode: 'lines', name: 'live metric', line: { color: '#22D3EE' } }],
    [points],
  )

  const start = async () => {
    setPoints([])
    setMessage('')
    if (!backendOnline) {
      setMessage('Start the Python backend on port 8000 to train.')
      return
    }
    const res = await api.startTrain({
      project,
      algorithm,
      ...cfg,
      ent_coef: algorithm === 'SAC' ? 'auto_0.1' : cfg.ent_coef,
      device: 'cpu',
    })
    setSession(res.id)
    setStatus(res.status)
  }

  return (
    <section className="panel p-3 space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <div className="text-[13px] font-medium">Training controls</div>
          <div className="text-[12px]" style={{ color: 'var(--muted)' }}>
            Python backend · original algorithms · WebSocket metrics
          </div>
        </div>
        <span className="kicker">{status}</span>
      </div>
      <div className="grid gap-3 md:grid-cols-4">
        <label className="text-xs">
          Algorithm
          <select className="input mt-1" value={algorithm} onChange={(e) => setAlgorithm(e.target.value)}>
            {algorithms.map((a) => (
              <option key={a}>{a}</option>
            ))}
          </select>
        </label>
        {keys.map((key) => (
          <label key={key} className="text-xs">
            {key}
            <input
              className="input mt-1"
              type="number"
              step="any"
              value={(cfg as Record<string, number>)[key]}
              onChange={(e) => setCfg({ ...cfg, [key]: Number(e.target.value) })}
            />
          </label>
        ))}
      </div>
      <div className="flex flex-wrap gap-2">
        <button className="btn btn-primary" onClick={start}>Start training</button>
        <button className="btn" disabled={!session} onClick={() => session && api.pause(session)}>Pause</button>
        <button className="btn" disabled={!session} onClick={() => session && api.resume(session)}>Resume</button>
        <button className="btn" disabled={!session} onClick={() => session && api.stop(session)}>Stop</button>
        <button className="btn" onClick={() => { setSession(null); setPoints([]); setStatus('idle'); setMessage('') }}>Reset</button>
        <button className="btn" disabled={!session} onClick={() => session && api.status(session).then((s) => setMessage(s.checkpoint || 'No checkpoint yet'))}>Save checkpoint</button>
        <button className="btn" disabled={!session} onClick={() => session && api.status(session).then((s) => setMessage(s.checkpoint ? `Loaded ${s.checkpoint}` : 'Train first to produce a checkpoint'))}>Load trained model</button>
      </div>
      {points.length > 0 && <Chart data={chart} title="Streamed training metric" />}
      {message && <pre className="mono text-xs whitespace-pre-wrap" style={{ color: 'var(--muted)' }}>{message}</pre>}
    </section>
  )
}
