import { useEffect, useRef } from 'react'
import Plotly from 'plotly.js-dist-min'
import { useLab } from '../store'

type Trace = {
  x?: (number | string)[]
  y?: number[]
  z?: number[][]
  type?: string
  mode?: string
  name?: string
  marker?: Record<string, unknown>
  line?: Record<string, unknown>
}

export function Chart({
  data,
  title,
  height = 260,
  layout,
}: {
  data: Trace[]
  title?: string
  height?: number
  layout?: Record<string, unknown>
}) {
  const ref = useRef<HTMLDivElement>(null)
  const theme = useLab((s) => s.theme)

  useEffect(() => {
    if (!ref.current) return
    const dark = theme === 'dark'
    Plotly.react(
      ref.current,
      data as never,
      {
        title: title ? { text: title, font: { size: 12, color: dark ? '#e7e4dc' : '#1c1a16' } } : undefined,
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        font: { family: 'Geist, sans-serif', color: dark ? '#9a958a' : '#5f5a50', size: 11 },
        margin: { t: title ? 32 : 12, r: 12, b: 36, l: 44 },
        xaxis: { gridcolor: dark ? '#2a3140' : '#d5d0c4', zeroline: false, linecolor: dark ? '#2a3140' : '#d5d0c4' },
        yaxis: { gridcolor: dark ? '#2a3140' : '#d5d0c4', zeroline: false, linecolor: dark ? '#2a3140' : '#d5d0c4' },
        legend: { orientation: 'h' },
        ...layout,
      } as never,
      { displayModeBar: false, responsive: true },
    )
  }, [data, title, layout, theme])

  return <div ref={ref} style={{ width: '100%', height }} />
}
