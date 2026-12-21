export type Theme = 'dark' | 'light'
export type Lang = 'en' | 'fr' | 'ar'
export type ProjectId = 'reasoning' | 'iomt' | 'glove' | 'agents' | 'energy'

export type MetricStats = {
  mean: number
  std: number
  values: number[]
  seeds: number[]
}

export type TaskSummary = {
  task: string
  available: boolean
  methods: Record<string, Record<string, MetricStats>>
  note?: string
}
