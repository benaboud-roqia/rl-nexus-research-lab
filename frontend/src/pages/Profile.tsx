import { useState } from 'react'
import { useLab } from '../store'
import { PageHeader } from '../components/PageHeader'

export function Profile() {
  const { profile, setProfile } = useLab()
  const [form, setForm] = useState(profile)
  return (
    <div className="mx-auto max-w-2xl space-y-4">
      <PageHeader kicker="Author" title="Roqia Benaboud">
        Artificial Intelligence & Data Science · Larbi Ben M'hidi University, Algeria
      </PageHeader>
      <p className="text-sm leading-7">This laboratory presents five reproducible reinforcement learning studies as an interactive research instrument. The interface is a portfolio and teaching layer over the original training scripts and versioned results.</p>
      <div className="panel space-y-3 p-4">
        <label className="text-xs">GitHub URL<input className="input mt-1" value={form.github} onChange={(e) => setForm({ ...form, github: e.target.value })} placeholder="https://github.com/..." /></label>
        <label className="text-xs">LinkedIn URL<input className="input mt-1" value={form.linkedin} onChange={(e) => setForm({ ...form, linkedin: e.target.value })} placeholder="https://linkedin.com/in/..." /></label>
        <label className="text-xs">Kaggle URL<input className="input mt-1" value={form.kaggle} onChange={(e) => setForm({ ...form, kaggle: e.target.value })} placeholder="https://kaggle.com/..." /></label>
        <button className="btn btn-primary" onClick={() => setProfile(form)}>Save links</button>
      </div>
      <div className="flex flex-wrap gap-2">
        {profile.github && <a className="btn" href={profile.github} target="_blank" rel="noreferrer">GitHub</a>}
        {profile.linkedin && <a className="btn" href={profile.linkedin} target="_blank" rel="noreferrer">LinkedIn</a>}
        {profile.kaggle && <a className="btn" href={profile.kaggle} target="_blank" rel="noreferrer">Kaggle</a>}
      </div>
    </div>
  )
}
