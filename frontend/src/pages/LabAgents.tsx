import { useEffect, useState } from 'react'
import { Chart } from '../components/Chart'
import { ResultsTable } from '../components/ResultsTable'
import { TrainingDock } from '../components/TrainingDock'
import { useLabEnv } from '../lib/lab'
import { api } from '../lib/api'
import { useLab } from '../store'
import { DispatchScene } from '../three/Dispatch'
import { PageHeader } from '../components/PageHeader'

type AgentFrame = {
  t: number
  queues: [number, number]
  actions: [number, number]
  arrivals: [number, number]
  reward: number
  lost: number
  served: number
  done?: boolean
}

export function LabAgents() {
  const { backendOnline } = useLab()
  const [policy, setPolicy] = useState('fixed')
  const [speed, setSpeed] = useState(350)
  const [running, setRunning] = useState(true)
  const [seed, setSeed] = useState(100000)
  const [a0, setA0] = useState(0)
  const [a1, setA1] = useState(1)
  const { frames, error, reset, last } = useLabEnv<AgentFrame>('agents', policy, seed, running, speed, [a0, a1])
  const totals = frames.reduce((s, f) => ({ reward: s.reward + f.reward, lost: s.lost + f.lost, served: s.served + f.served }), { reward: 0, lost: 0, served: 0 })

  useEffect(() => {
    if (backendOnline) api.prepareLab(7).catch(() => undefined)
  }, [backendOnline])

  return (
    <div className="space-y-5">
      <PageHeader kicker="Experiment 04" title="Independent Q-learning dispatch">
        Live rollout of experiments/agents/train.py. Two workers, two queues, shared reward, arrival rates 0.55 and 0.25.
      </PageHeader>
      {error && <pre className="mono text-xs whitespace-pre-wrap">{error}</pre>}
      <div className="grid gap-4 lg:grid-cols-[1.2fr_0.8fr]">
        <div className="scene"><DispatchScene q0={last?.queues[0] ?? 1} q1={last?.queues[1] ?? 1} a0={last?.actions[0] ?? 0} a1={last?.actions[1] ?? 1} /></div>
        <div className="panel space-y-3 p-4">
          <div className="text-sm">Agents supported by the original task: 2</div>
          <label className="text-xs">Policy
            <select className="input mt-1" value={policy} onChange={(e) => setPolicy(e.target.value)}>
              <option value="fixed">Fixed split</option>
              <option value="manual">Manual dispatch</option>
              <option value="IQL">Trained IQL</option>
            </select>
          </label>
          {policy === 'manual' && (
            <div className="grid grid-cols-2 gap-2">
              <label className="text-xs">Worker 0
                <select className="input mt-1" value={a0} onChange={(e) => setA0(Number(e.target.value))}>
                  <option value={0}>Queue 0</option>
                  <option value={1}>Queue 1</option>
                </select>
              </label>
              <label className="text-xs">Worker 1
                <select className="input mt-1" value={a1} onChange={(e) => setA1(Number(e.target.value))}>
                  <option value={0}>Queue 0</option>
                  <option value={1}>Queue 1</option>
                </select>
              </label>
            </div>
          )}
          <label className="text-xs">Tick interval {speed} ms
            <input className="mt-1 w-full" type="range" min={120} max={800} value={speed} onChange={(e) => setSpeed(Number(e.target.value))} />
          </label>
          <label className="text-xs">Seed
            <input className="input mt-1" type="number" value={seed} onChange={(e) => setSeed(Number(e.target.value))} />
          </label>
          <button className="btn" onClick={() => setRunning((v) => !v)}>{running ? 'Pause environment' : 'Resume environment'}</button>
          <button className="btn" onClick={() => reset(seed)}>Reset episode</button>
        </div>
      </div>
      <div className="status-row">
        {[['Cumulative reward', totals.reward.toFixed(2)], ['Completed tasks', totals.served], ['Lost tasks', totals.lost], ['Cooperation efficiency', totals.served + totals.lost ? (totals.served / (totals.served + totals.lost)).toFixed(3) : '—']].map(([k, v]) => (
          <div key={String(k)}><div className="label">{k}</div><div className="value">{v}</div></div>
        ))}
      </div>
      {last && (
        <div className="panel p-4 text-sm">
          Decision: worker 0 → queue {last.actions[0]}, worker 1 → queue {last.actions[1]}. Arrivals {last.arrivals[0]} / {last.arrivals[1]}.
        </div>
      )}
      {frames.length > 0 && <div className="panel p-4"><Chart data={[{ x: frames.map((f) => f.t), y: frames.map((f) => f.reward), type: 'scatter', mode: 'lines', name: 'reward', line: { color: '#8B5CF6' } }]} title="Shared reward from the Python dispatch task" /></div>}
      <section className="panel p-4"><ResultsTable task="agents" /></section>
      <TrainingDock project="agents" algorithms={['IQL']} />
    </div>
  )
}
