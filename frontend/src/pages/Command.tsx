import { useEffect, useMemo, useState } from 'react'
import { BENCHMARKS } from '../data/benchmarks'
import { PROJECTS } from '../data/projects'
import { api, download } from '../lib/api'
import { formatStat } from '../lib/stats'
import { useLab } from '../store'
import { Chart } from '../components/Chart'
import { PageHeader } from '../components/PageHeader'
import { ResultsTable } from '../components/ResultsTable'

export function Command() {
  const { backendOnline } = useLab()
  const [project, setProject] = useState('all')
  const [algorithm, setAlgorithm] = useState('all')
  const [seed, setSeed] = useState('all')
  const [metric, setMetric] = useState('return')
  const [dash, setDash] = useState<Record<string, unknown> | null>(null)
  const [hw, setHw] = useState<Record<string, unknown> | null>(null)

  useEffect(() => {
    if (!backendOnline) return
    api.dashboard().then(setDash).catch(() => undefined)
    const id = setInterval(() => api.hardware().then(setHw).catch(() => undefined), 2500)
    return () => clearInterval(id)
  }, [backendOnline])

  const tasks = Object.keys(BENCHMARKS).filter((t) => project === 'all' || t.includes(project) || (project === 'reasoning' && t.startsWith('reasoning')))
  const methods = useMemo(() => {
    const set = new Set<string>()
    tasks.forEach((t) => Object.keys(BENCHMARKS[t].methods).forEach((m) => set.add(m)))
    return ['all', ...set]
  }, [tasks])

  const iomt = BENCHMARKS.iomt.methods
  const chart = [
    { x: ['fixed', 'DQN', 'PPO'], y: [iomt.fixed.false_alarms.mean, iomt.DQN.false_alarms.mean, iomt.PPO.false_alarms.mean], type: 'bar', name: 'false alarms', marker: { color: '#7d8aa3' } },
  ]

  const hardware = (hw || (dash?.hardware as Record<string, unknown>) || {}) as {
    cpu_percent?: number
    ram_percent?: number
    gpu?: { available?: boolean; name?: string }
  }

  const rows = tasks.flatMap((task) =>
    Object.entries(BENCHMARKS[task].methods)
      .filter(([m]) => algorithm === 'all' || m === algorithm)
      .map(([method, metrics]) => {
        const key = metrics[metric] ? metric : Object.keys(metrics)[0]
        const s = metrics[key]
        const value = seed === 'all' ? formatStat(s.mean, s.std) : s.values[['7', '42', '91'].indexOf(seed)]?.toFixed(5)
        return { task, method, key, value }
      }),
  )

  return (
    <div className="space-y-4">
      <PageHeader kicker="Runs" title="Reference experiments">
        Eighteen versioned runs: six tasks, seeds 7, 42 and 91. Values below are measured means, not live estimates.
      </PageHeader>
      <div className="status-row">
        <div><div className="label">Reference runs</div><div className="value">18</div></div>
        <div><div className="label">Saved checkpoints</div><div className="value">45</div></div>
        <div><div className="label">Active sessions</div><div className="value">{String((dash?.active_training_sessions as number) ?? 0)}</div></div>
        <div><div className="label">Protocol</div><div className="value">held-out eval</div></div>
        <div><div className="label">CPU</div><div className="value">{hardware.cpu_percent != null ? `${hardware.cpu_percent.toFixed(0)}%` : '—'}</div></div>
        <div><div className="label">GPU</div><div className="value">{hardware.gpu?.available ? hardware.gpu.name || 'CUDA' : 'CPU'}</div></div>
        <div><div className="label">RAM</div><div className="value">{hardware.ram_percent != null ? `${hardware.ram_percent.toFixed(0)}%` : '—'}</div></div>
        <div><div className="label">Seeds</div><div className="value">7 / 42 / 91</div></div>
      </div>
      <div className="panel grid gap-3 p-3 md:grid-cols-4">
        <label className="text-[12px]" style={{ color: 'var(--muted)' }}>Project
          <select className="input mt-1" value={project} onChange={(e) => setProject(e.target.value)}>
            <option value="all">all</option>
            {PROJECTS.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
          </select>
        </label>
        <label className="text-[12px]" style={{ color: 'var(--muted)' }}>Algorithm
          <select className="input mt-1" value={algorithm} onChange={(e) => setAlgorithm(e.target.value)}>
            {methods.map((m) => <option key={m}>{m}</option>)}
          </select>
        </label>
        <label className="text-[12px]" style={{ color: 'var(--muted)' }}>Seed
          <select className="input mt-1" value={seed} onChange={(e) => setSeed(e.target.value)}>
            {['all', '7', '42', '91'].map((s) => <option key={s}>{s}</option>)}
          </select>
        </label>
        <label className="text-[12px]" style={{ color: 'var(--muted)' }}>Metric
          <select className="input mt-1" value={metric} onChange={(e) => setMetric(e.target.value)}>
            {['return', 'test_accuracy', 'false_alarms', 'samples', 'lost', 'energy'].map((m) => <option key={m}>{m}</option>)}
          </select>
        </label>
      </div>
      <div className="grid gap-4 xl:grid-cols-[1.15fr_0.85fr]">
        <div className="panel overflow-x-auto">
          <table className="table">
            <thead>
              <tr><th>Task</th><th>Method</th><th>Metric</th><th className="num">Value</th></tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={`${r.task}-${r.method}-${r.key}`}>
                  <td className="mono">{r.task}</td>
                  <td>{r.method}</td>
                  <td>{r.key}</td>
                  <td className="num kpi">{r.value}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="panel p-3">
          <div className="mb-1 text-[12px]" style={{ color: 'var(--muted)' }}>Figure. IoMT false alarms per episode, measured means.</div>
          <Chart data={chart} />
        </div>
      </div>
      <div className="panel p-3">
        <div className="mb-2 text-[13px] font-medium">IoMT comparison table</div>
        <ResultsTable task="iomt" />
      </div>
      <div className="panel p-3">
        <div className="mb-2 text-[13px] font-medium">Session log</div>
        <p className="text-[13px]" style={{ color: 'var(--muted)' }}>
          Control tasks: 8,192 steps, 16 matched evaluation episodes. Agents: 1,500 training episodes, 100 greedy evaluations. Reasoning: 30 warm-up steps, then 200 RL rounds.
        </p>
        {Array.isArray(dash?.history) && (dash?.history as { session_id: string; project: string; algorithm: string; status: string }[]).length > 0 ? (
          <table className="table mt-2">
            <thead><tr><th>Session</th><th>Project</th><th>Algorithm</th><th>Status</th></tr></thead>
            <tbody>
              {(dash?.history as { session_id: string; project: string; algorithm: string; status: string }[]).map((h) => (
                <tr key={h.session_id}><td className="mono">{h.session_id}</td><td>{h.project}</td><td>{h.algorithm}</td><td>{h.status}</td></tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p className="mt-2 text-[13px]">No training session has been logged yet.</p>
        )}
      </div>
      <div className="flex flex-wrap gap-2">
        <button className="btn" onClick={() => download('/api/export/pdf')}>Export PDF</button>
        <button className="btn" onClick={() => download('/api/export/csv')}>Export CSV</button>
        <button className="btn" onClick={() => download('/api/export/json')}>Export JSON</button>
      </div>
    </div>
  )
}
