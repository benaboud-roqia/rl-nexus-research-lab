import { BENCHMARKS } from '../data/benchmarks'
import { formatStat } from '../lib/stats'

export function ResultsTable({ task }: { task: string }) {
  const block = BENCHMARKS[task]
  if (!block) return null
  const methods = Object.keys(block.methods)
  const metrics = Object.keys(block.methods[methods[0]])
  return (
    <div className="overflow-x-auto">
      <table className="table">
        <thead>
          <tr>
            <th>Method</th>
            {metrics.map((m) => (
              <th key={m}>{m}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {methods.map((method) => (
            <tr key={method}>
              <td className="mono">{method}</td>
              {metrics.map((metric) => {
                const s = block.methods[method][metric]
                return (
                  <td key={metric} className="kpi">
                    {formatStat(s.mean, s.std)}
                  </td>
                )
              })}
            </tr>
          ))}
        </tbody>
      </table>
      <p className="mt-2 text-xs" style={{ color: 'var(--muted)' }}>
        {block.note} Higher return is better within a task. Do not compare raw scales across tasks.
      </p>
    </div>
  )
}
