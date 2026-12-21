import { NavLink, Outlet, useLocation } from 'react-router-dom'
import { Moon, Sun } from 'lucide-react'
import { useEffect } from 'react'
import { api } from '../lib/api'
import { useLab } from '../store'

const groups = [
  {
    label: 'Laboratory',
    links: [
      { to: '/command', label: 'Runs' },
      { to: '/lab/reasoning', label: '01  Reasoning' },
      { to: '/lab/iomt', label: '02  IoMT thresholds' },
      { to: '/lab/glove', label: '03  NeuroGlove' },
      { to: '/lab/agents', label: '04  Dispatch' },
      { to: '/lab/energy', label: '05  Radio power' },
    ],
  },
  {
    label: 'Analysis',
    links: [
      { to: '/arena', label: 'Paired comparison' },
      { to: '/nexa', label: 'NEXA notes' },
      { to: '/publication', label: 'Manuscript' },
      { to: '/source', label: 'Source files' },
      { to: '/profile', label: 'Author' },
    ],
  },
]

export function Layout() {
  const location = useLocation()
  const { theme, setTheme, backendOnline, setBackendOnline } = useLab()

  useEffect(() => {
    document.documentElement.classList.toggle('light', theme === 'light')
  }, [theme])

  useEffect(() => {
    const ping = () => api.health().then(() => setBackendOnline(true)).catch(() => setBackendOnline(false))
    ping()
    const id = window.setInterval(ping, 4000)
    return () => window.clearInterval(id)
  }, [setBackendOnline, location.pathname])

  return (
    <div className="flex min-h-screen">
      <aside className="hidden w-[220px] shrink-0 border-r md:flex md:flex-col" style={{ borderColor: 'var(--line)', background: 'var(--surface)' }}>
        <NavLink to="/" className="border-b px-4 py-4" style={{ borderColor: 'var(--line)' }}>
          <div className="text-[13px] font-medium">RL Nexus</div>
          <div className="text-[12px]" style={{ color: 'var(--muted)' }}>Research laboratory</div>
        </NavLink>
        <nav className="flex-1 space-y-5 overflow-auto p-3">
          {groups.map((g) => (
            <div key={g.label}>
              <div className="mb-1 px-2 text-[11px]" style={{ color: 'var(--muted)' }}>{g.label}</div>
              {g.links.map((l) => (
                <NavLink key={l.to} to={l.to} className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                  {l.label}
                </NavLink>
              ))}
            </div>
          ))}
        </nav>
        <div className="border-t px-4 py-3 text-[12px]" style={{ borderColor: 'var(--line)', color: 'var(--muted)' }}>
          Roqia Benaboud
        </div>
      </aside>
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex flex-wrap items-center justify-between gap-3 border-b px-4 py-2" style={{ borderColor: 'var(--line)', background: 'var(--surface)' }}>
          <div className="text-[12px]" style={{ color: 'var(--muted)' }}>
            {backendOnline ? 'Python backend connected · port 8000' : 'Python backend offline · start backend/run.py'}
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <button className="btn" onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')} aria-label="Toggle theme">
              {theme === 'dark' ? <Sun size={14} /> : <Moon size={14} />}
            </button>
          </div>
        </header>
        <div className="flex gap-2 overflow-x-auto border-b px-3 py-2 md:hidden" style={{ borderColor: 'var(--line)' }}>
          {groups.flatMap((g) => g.links).map((l) => (
            <NavLink key={l.to} to={l.to} className="btn whitespace-nowrap">{l.label}</NavLink>
          ))}
        </div>
        <main className="flex-1 p-4 md:px-6 md:py-5">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
