import { useEffect, useState } from 'react'
import { ResultsTable } from '../components/ResultsTable'
import { Chart } from '../components/Chart'
import { TrainingDock } from '../components/TrainingDock'
import { Eq } from '../components/Katex'
import { PageHeader } from '../components/PageHeader'
import { api } from '../lib/api'
import { useLab } from '../store'

type Prediction = {
  prediction: number
  target: number
  reward: number
  probabilities: number[]
  checkpoint?: string
}

export function LabReasoning() {
  const { backendOnline } = useLab()
  const [a, setA] = useState(3)
  const [b, setB] = useState(8)
  const [model, setModel] = useState<'tiny' | 'distilgpt2'>('tiny')
  const [algo, setAlgo] = useState('GRPO')
  const [pred, setPred] = useState<Prediction | null>(null)
  const [error, setError] = useState('')
  const [status, setStatus] = useState('')

  const generate = () => {
    let x = Math.floor(Math.random() * 10)
    let y = Math.floor(Math.random() * 10)
    while (x === y) y = Math.floor(Math.random() * 10)
    setA(x)
    setB(y)
  }

  const run = async () => {
    if (!backendOnline) {
      setError('Start the Python backend to query the trained model.')
      return
    }
    setError('')
    try {
      const res = await api.predictReason({ a, b, model, algorithm: algo, seed: 7 })
      setPred(res)
    } catch (err) {
      setPred(null)
      setError(String(err))
    }
  }

  useEffect(() => {
    if (!backendOnline) return
    api.prepareLab(7).then((s) => setStatus(`${s.status}: ${s.detail}`)).catch(() => undefined)
    const id = window.setInterval(() => {
      api.labStatus().then((s) => setStatus(`${s.status}: ${s.detail}`)).catch(() => undefined)
    }, 2500)
    return () => window.clearInterval(id)
  }, [backendOnline])

  useEffect(() => {
    if (backendOnline) run().catch(() => undefined)
  }, [backendOnline, a, b, model, algo])

  const probs = pred?.probabilities ?? Array(10).fill(0)

  return (
    <div className="space-y-5">
      <PageHeader kicker="Experiment 01" title="Verifiable rewards on digit pairs">
        The Tiny Transformer is trained with the original protocol and queried on the backend. DistilGPT-2 uses the frozen-backbone digit head when a checkpoint is available. Internal reasoning is not observed.
      </PageHeader>
      {status && <p className="text-[12px]" style={{ color: 'var(--muted)' }}>{status}</p>}
      <div className="grid gap-4 lg:grid-cols-2">
        <section className="panel p-4 space-y-3">
          <div className="flex gap-2">
            <button className="btn" onClick={generate}>Generate question</button>
            <select className="input" value={model} onChange={(e) => setModel(e.target.value as 'tiny' | 'distilgpt2')}>
              <option value="tiny">Tiny Transformer</option>
              <option value="distilgpt2">DistilGPT-2</option>
            </select>
            <select className="input" value={algo} onChange={(e) => setAlgo(e.target.value)}>
              {['warmup', 'continued_SFT', 'GRPO', 'PPO'].map((m) => <option key={m}>{m}</option>)}
            </select>
          </div>
          <label className="text-xs">Prompt
            <input className="input mt-1" value={`Which number is larger, ${a} or ${b}?`} readOnly />
          </label>
          <div className="grid grid-cols-2 gap-2">
            <label className="text-xs">A<input className="input mt-1" type="number" min={0} max={9} value={a} onChange={(e) => setA(Number(e.target.value))} /></label>
            <label className="text-xs">B<input className="input mt-1" type="number" min={0} max={9} value={b} onChange={(e) => setB(Number(e.target.value))} /></label>
          </div>
          <button className="btn btn-primary" onClick={run}>Query trained model</button>
          <div className="kpi">Prediction {pred ? pred.prediction : '—'} · reward {pred ? pred.reward : '—'}</div>
          <Eq block tex={'r(y,x)=\\mathbf{1}[y=\\max(a,b)]'} />
          {error && <pre className="mono text-xs whitespace-pre-wrap">{error}</pre>}
          <Chart data={[{ x: [...Array(10).keys()], y: probs, type: 'bar', name: 'P(digit)', marker: { color: '#8B5CF6' } }]} title="Token probability distribution from the trained model" />
        </section>
        <section className="panel p-4 space-y-3">
          <div className="font-medium">Measured {model === 'tiny' ? 'Tiny Transformer' : 'DistilGPT-2'} results</div>
          <ResultsTable task={model === 'tiny' ? 'reasoning-tiny' : 'reasoning-distilgpt2'} />
          <p className="text-sm" style={{ color: 'var(--muted)' }}>
            Supervised continuation has direct access to training labels. GRPO and PPO only see the verifiable reward. DistilGPT-2 RL accuracy fell under this frozen-backbone protocol.
          </p>
        </section>
      </div>
      <TrainingDock project="reasoning" algorithms={['GRPO', 'PPO', 'continued_SFT']} />
    </div>
  )
}
