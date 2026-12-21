import { useEffect, useState } from 'react'
import { api } from '../lib/api'
import { useLab } from '../store'

const FALLBACK = [
  'README.md',
  'control.py',
  'reasoning/train.py',
  'iomt/task.py',
  'glove/task.py',
  'agents/train.py',
  'energy/task.py',
  'results/README.md',
]

export function Source() {
  const { backendOnline } = useLab()
  const [files, setFiles] = useState<string[]>(FALLBACK)
  const [active, setActive] = useState('README.md')
  const [text, setText] = useState('Start the backend to browse the original experiment sources, or open the experiments/ folder in the repository.')

  useEffect(() => {
    if (!backendOnline) return
    api.sourceList().then((r) => setFiles(r.files)).catch(() => undefined)
  }, [backendOnline])

  useEffect(() => {
    if (!backendOnline) return
    api.sourceFile(active).then(setText).catch((e) => setText(String(e)))
  }, [active, backendOnline])

  return (
    <div className="grid gap-4 lg:grid-cols-[240px_1fr]">
      <div className="panel max-h-[70vh] overflow-auto p-3">
        {files.map((f) => (
          <button key={f} className={`nav-link w-full text-left ${active === f ? 'active' : ''}`} onClick={() => setActive(f)}>{f}</button>
        ))}
      </div>
      <pre className="panel mono max-h-[70vh] overflow-auto p-4 text-xs whitespace-pre-wrap">{text}</pre>
    </div>
  )
}
