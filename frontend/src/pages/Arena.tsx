import { useMemo, useState } from 'react'
import { BENCHMARKS } from '../data/benchmarks'
import { Chart } from '../components/Chart'
import { formatStat, welch } from '../lib/stats'
import { download } from '../lib/api'
import { PageHeader } from '../components/PageHeader'

const PAIRS = [
  { task: 'glove', a: 'DQN', b: 'DoubleDQN', metric: 'return' },
  { task: 'energy', a: 'SAC', b: 'PPO', metric: 'return' },
  { task: 'reasoning-tiny', a: 'GRPO', b: 'PPO', metric: 'test_accuracy' },
  { task: 'iomt', a: 'DQN', b: 'fixed', metric: 'return' },
  { task: 'agents', a: 'IQL', b: 'fixed', metric: 'return' },
  { task: 'energy', a: 'SAC', b: 'fixed', metric: 'energy' },
]

export function Arena() {
  const [idx, setIdx] = useState(0)
  const pair = PAIRS[idx]
  const left = BENCHMARKS[pair.task].methods[pair.a][pair.metric]
  const right = BENCHMARKS[pair.task].methods[pair.b][pair.metric]
  const cmp = useMemo(() => welch(left.values, right.values), [left, right])
  const enough = left.values.length >= 3 && right.values.length >= 3

  return (
    <div className="space-y-5">
      <PageHeader kicker="Paired comparison" title="Same protocol, two methods">
        Comparisons use the versioned three-seed tables. A winner is not declared unless the measured means and variability are shown together. Three trials remain exploratory.
      </PageHeader>
      <div className="flex flex-wrap gap-2">
        {PAIRS.map((p, i) => (
          <button key={i} className={`btn ${i === idx ? 'btn-primary' : ''}`} onClick={() => setIdx(i)}>
            {p.a} vs {p.b}
          </button>
        ))}
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        <div className="panel p-4">
          <div className="text-xs" style={{ color: 'var(--muted)' }}>{pair.task} · {pair.a}</div>
          <div className="kpi mt-2 text-2xl">{formatStat(left.mean, left.std)}</div>
          <div className="mt-2 text-sm">seeds {left.values.map((v) => v.toFixed(3)).join(' · ')}</div>
        </div>
        <div className="panel p-4">
          <div className="text-xs" style={{ color: 'var(--muted)' }}>{pair.task} · {pair.b}</div>
          <div className="kpi mt-2 text-2xl">{formatStat(right.mean, right.std)}</div>
          <div className="mt-2 text-sm">seeds {right.values.map((v) => v.toFixed(3)).join(' · ')}</div>
        </div>
      </div>
      <div className="panel p-4">
        <Chart
          data={[
            { x: ['7', '42', '91'], y: left.values, type: 'bar', name: pair.a, marker: { color: '#8B5CF6' } },
            { x: ['7', '42', '91'], y: right.values, type: 'bar', name: pair.b, marker: { color: '#22D3EE' } },
          ]}
          title={`${pair.metric} across seeds`}
        />
      </div>
      <div className="panel space-y-2 p-4 text-sm">
        <div>Mean difference ({pair.a} − {pair.b}): <span className="kpi">{cmp.delta.toFixed(4)}</span></div>
        <div>Welch t statistic on n=3: <span className="kpi">{cmp.t.toFixed(3)}</span></div>
        <div>Sample efficiency / compute: original control runs used 8,192 environment steps; reasoning used 200 RL rounds; agents used 1,500 episodes.</div>
        <div>Convergence speed is not plotted here because the versioned files store evaluation scores, not full training curves.</div>
        {!enough && <div>Not enough seeds for a comparison.</div>}
        <div style={{ color: 'var(--muted)' }}>No winner is declared from three exploratory seeds alone.</div>
      </div>
      <div className="flex gap-2">
        <button className="btn" onClick={() => download(`/api/export/csv?task=${pair.task}`)}>Export comparison CSV</button>
        <button className="btn" onClick={() => download(`/api/export/latex?task=${pair.task}`)}>Export LaTeX table</button>
        <button className="btn" onClick={() => download(`/api/export/pdf?task=${pair.task}`)}>Export PDF</button>
      </div>
    </div>
  )
}
