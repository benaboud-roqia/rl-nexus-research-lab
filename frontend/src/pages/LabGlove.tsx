import { useEffect, useState } from 'react'
import { Chart } from '../components/Chart'
import { ResultsTable } from '../components/ResultsTable'
import { TrainingDock } from '../components/TrainingDock'
import { Eq } from '../components/Katex'
import { useLabEnv } from '../lib/lab'
import { api } from '../lib/api'
import { useLab } from '../store'
import { GloveScene } from '../three/Glove'
import { PageHeader } from '../components/PageHeader'

type GloveFrame = {
  t: number
  motion: number
  signal: number
  last: number
  action: number
  error: number
  cost: number
  sampled: boolean
  reward: number
  done?: boolean
}

export function LabGlove() {
  const { backendOnline } = useLab()
  const [policy, setPolicy] = useState('fixed')
  const [action, setAction] = useState(1)
  const [running, setRunning] = useState(true)
  const [seed, setSeed] = useState(100000)
  const [sensor, setSensor] = useState('Synthetic scalar from experiments/glove/task.py. Not EMG.')
  const { frames, error, reset, last } = useLabEnv<GloveFrame>('glove', policy, seed, running, 180, action)
  const samples = frames.filter((f) => f.sampled).length

  useEffect(() => {
    if (backendOnline) api.prepareLab(7).catch(() => undefined)
  }, [backendOnline])

  return (
    <div className="space-y-5">
      <PageHeader kicker="Experiment 03" title="Adaptive sampling on a synthetic glove">
        Live rollout of the original sampling task. The signal is a synthetic scalar, not EMG. Sampling cost follows the published values 0, 0.035 and 0.105.
      </PageHeader>
      {error && <pre className="mono text-xs whitespace-pre-wrap">{error}</pre>}
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="scene"><GloveScene active={last?.sampled ? 'imu' : 'esp'} onSelect={(_, label) => setSensor(label)} /></div>
        <div className="panel space-y-3 p-4">
          <p className="text-sm">{sensor}</p>
          <label className="text-xs">Policy
            <select className="input mt-1" value={policy} onChange={(e) => setPolicy(e.target.value)}>
              <option value="fixed">Fixed normal sample</option>
              <option value="manual">Manual sampling</option>
              <option value="DQN">Trained DQN</option>
              <option value="DoubleDQN">Trained Double DQN</option>
            </select>
          </label>
          {policy === 'manual' && (
            <label className="text-xs">Sampling action
              <select className="input mt-1" value={action} onChange={(e) => setAction(Number(e.target.value))}>
                <option value={0}>Hold</option>
                <option value={1}>Normal sample</option>
                <option value={2}>Precise sample</option>
              </select>
            </label>
          )}
          <label className="text-xs">Seed
            <input className="input mt-1" type="number" value={seed} onChange={(e) => setSeed(Number(e.target.value))} />
          </label>
          <button className="btn" onClick={() => setRunning((v) => !v)}>{running ? 'Pause environment' : 'Resume environment'}</button>
          <button className="btn" onClick={() => reset(seed)}>Reset environment</button>
          <div className="kpi">Samples {samples} / {frames.length || 0}</div>
          <div className="kpi">Last error {last ? last.error.toFixed(3) : '—'}</div>
          <Eq block tex={'r= -|\\hat s - s| - c(a)'} />
        </div>
      </div>
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="panel p-4">
          <Chart data={[
            { x: frames.map((f) => f.t), y: frames.map((f) => f.signal), type: 'scatter', mode: 'lines', name: 'signal', line: { color: '#22D3EE' } },
            { x: frames.map((f) => f.t), y: frames.map((f) => f.last), type: 'scatter', mode: 'lines', name: 'reconstruction', line: { color: '#10B981' } },
          ]} title="Signal and reconstruction from the Python environment" />
        </div>
        <div className="panel p-4">
          <Chart data={[{ x: frames.map((f) => f.t), y: frames.map((f) => f.error), type: 'scatter', mode: 'lines', name: 'error', line: { color: '#8B5CF6' } }]} title="Reconstruction error" />
        </div>
      </div>
      <section className="panel p-4"><ResultsTable task="glove" /></section>
      <TrainingDock project="glove" algorithms={['DQN', 'DoubleDQN']} />
    </div>
  )
}
