import { useEffect, useState } from 'react'
import { Chart } from '../components/Chart'
import { ResultsTable } from '../components/ResultsTable'
import { TrainingDock } from '../components/TrainingDock'
import { Eq } from '../components/Katex'
import { useLabEnv } from '../lib/lab'
import { api } from '../lib/api'
import { useLab } from '../store'
import { CityScene } from '../three/City'
import { PageHeader } from '../components/PageHeader'

type EnergyFrame = {
  t: number
  queue: number
  link: number
  power: number
  sent: number
  dropped: number
  energy: number
  reward: number
  done?: boolean
}

export function LabEnergy() {
  const { backendOnline } = useLab()
  const [policy, setPolicy] = useState('fixed')
  const [powerAction, setPowerAction] = useState(0)
  const [running, setRunning] = useState(true)
  const [seed, setSeed] = useState(100000)
  const { frames, error, reset, last } = useLabEnv<EnergyFrame>('energy', policy, seed, running, 220, powerAction)
  const energy = frames.reduce((s, f) => s + f.energy, 0)
  const sent = frames.reduce((s, f) => s + f.sent, 0)
  const dropped = frames.reduce((s, f) => s + f.dropped, 0)

  useEffect(() => {
    if (backendOnline) api.prepareLab(7).catch(() => undefined)
  }, [backendOnline])

  return (
    <div className="space-y-5">
      <PageHeader kicker="Experiment 05" title="Transmission power under variable links">
        Live rollout of experiments/energy/task.py. Energy is the abstract total of p². These units are not watts or joules.
      </PageHeader>
      {error && <pre className="mono text-xs whitespace-pre-wrap">{error}</pre>}
      <div className="grid gap-4 lg:grid-cols-[1.2fr_0.8fr]">
        <div className="scene"><CityScene power={last?.power ?? 0.5} queue={last?.queue ?? 0} /></div>
        <div className="panel space-y-3 p-4">
          <label className="text-xs">Policy
            <select className="input mt-1" value={policy} onChange={(e) => setPolicy(e.target.value)}>
              <option value="fixed">Fixed half power</option>
              <option value="manual">Manual power</option>
              <option value="SAC">Trained SAC</option>
              <option value="PPO">Trained PPO</option>
            </select>
          </label>
          {policy === 'manual' && (
            <label className="text-xs">Manual action {powerAction.toFixed(2)}
              <input className="mt-1 w-full" type="range" min={-1} max={1} step={0.05} value={powerAction} onChange={(e) => setPowerAction(Number(e.target.value))} />
            </label>
          )}
          <label className="text-xs">Seed
            <input className="input mt-1" type="number" value={seed} onChange={(e) => setSeed(Number(e.target.value))} />
          </label>
          <button className="btn" onClick={() => setRunning((v) => !v)}>{running ? 'Pause environment' : 'Resume environment'}</button>
          <button className="btn" onClick={() => reset(seed)}>Reset environment</button>
          <Eq block tex={'r = s - 0.6 p^2 - 2d - 0.15 q'} />
          <div className="kpi">Energy {energy.toFixed(3)} abstract units</div>
          <div className="kpi">Throughput {sent.toFixed(3)}</div>
          <div className="kpi">Dropped {dropped.toFixed(3)}</div>
          <div className="kpi">Queue {(last?.queue ?? 0).toFixed(3)}</div>
          <div className="kpi">Efficiency {energy ? (sent / energy).toFixed(3) : '—'}</div>
        </div>
      </div>
      <div className="panel p-4">
        <Chart data={[
          { x: frames.map((f) => f.t), y: frames.map((f) => f.power), type: 'scatter', mode: 'lines', name: 'power', line: { color: '#8B5CF6' } },
          { x: frames.map((f) => f.t), y: frames.map((f) => f.link), type: 'scatter', mode: 'lines', name: 'link', line: { color: '#22D3EE' } },
          { x: frames.map((f) => f.t), y: frames.map((f) => f.energy), type: 'scatter', mode: 'lines', name: 'energy', line: { color: '#10B981' } },
        ]} title="Power, channel quality and abstract energy from the Python environment" />
      </div>
      <section className="panel p-4">
        <div className="mb-2 font-medium">Measured SAC versus PPO</div>
        <ResultsTable task="energy" />
      </section>
      <TrainingDock project="energy" algorithms={['SAC', 'PPO']} />
    </div>
  )
}
