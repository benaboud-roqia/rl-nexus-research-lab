export function mean(xs: number[]) {
  return xs.reduce((a, b) => a + b, 0) / Math.max(xs.length, 1)
}

export function std(xs: number[]) {
  if (xs.length < 2) return 0
  const m = mean(xs)
  return Math.sqrt(xs.reduce((a, b) => a + (b - m) ** 2, 0) / (xs.length - 1))
}

export function formatStat(meanValue: number, stdValue: number, digits = 3) {
  return `${meanValue.toFixed(digits)} ± ${stdValue.toFixed(digits)}`
}

/** Welch-style comparison on the three reported seeds. Exploratory only. */
export function welch(a: number[], b: number[]) {
  const ma = mean(a)
  const mb = mean(b)
  const va = std(a) ** 2
  const vb = std(b) ** 2
  const se = Math.sqrt(va / a.length + vb / b.length)
  const t = se === 0 ? 0 : (ma - mb) / se
  return { meanA: ma, meanB: mb, delta: ma - mb, t, n: a.length }
}
