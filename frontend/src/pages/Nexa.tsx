import { useState } from 'react'
import { api } from '../lib/api'
import { useLab } from '../store'
import { PageHeader } from '../components/PageHeader'

const LOCAL: Record<string, string> = {
  en: 'NEXA is running locally. Ask about GRPO, PPO, DQN, rewards, or the saved results.',
  fr: 'NEXA fonctionne en local. Demandez GRPO, PPO, DQN, les récompenses ou les résultats.',
  ar: 'تعمل NEXA محليا. اسأل عن الخوارزميات أو دوال المكافأة أو النتائج المحفوظة.',
}

export function Nexa() {
  const { lang, setLang, backendOnline } = useLab()
  const [input, setInput] = useState('Explain GRPO')
  const [log, setLog] = useState<{ role: string; text: string }[]>([{ role: 'nexa', text: LOCAL[lang] }])

  const send = async () => {
    const message = input.trim()
    if (!message) return
    setLog((l) => [...l, { role: 'user', text: message }])
    setInput('')
    if (!backendOnline) {
      setLog((l) => [...l, { role: 'nexa', text: 'Start the Python backend to query NEXA.' }])
      return
    }
    try {
      const res = await api.nexa(message, lang)
      setLog((l) => [...l, { role: 'nexa', text: res.answer }])
    } catch (err) {
      setLog((l) => [...l, { role: 'nexa', text: String(err) }])
    }
  }

  return (
    <div className="space-y-4">
      <PageHeader kicker="Notes" title="NEXA">
        English, French and Arabic. Cloud or Ollama keys stay on the backend.
      </PageHeader>
      <div className="flex gap-2">
        {(['en', 'fr', 'ar'] as const).map((l) => (
          <button key={l} className={`btn ${lang === l ? 'btn-primary' : ''}`} onClick={() => setLang(l)}>{l.toUpperCase()}</button>
        ))}
      </div>
      <div className="panel min-h-[360px] space-y-3 p-4">
        {log.map((m, i) => (
          <div key={i} className={`max-w-3xl rounded-xl px-3 py-2 text-sm ${m.role === 'user' ? 'ml-auto' : ''}`} style={{ background: 'var(--surface-2)' }}>
            {m.text}
          </div>
        ))}
      </div>
      <div className="flex gap-2">
        <input className="input" value={input} onChange={(e) => setInput(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && send()} />
        <button className="btn btn-primary" onClick={send}>Send</button>
      </div>
    </div>
  )
}
