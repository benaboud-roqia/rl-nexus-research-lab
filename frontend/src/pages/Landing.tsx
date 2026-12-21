import { useNavigate } from 'react-router-dom'
import { LandingNetwork } from '../three/LandingNetwork'
import { PROJECTS } from '../data/projects'
import { BENCHMARKS } from '../data/benchmarks'
import type { ProjectId } from '../types'

const HEADLINES: Record<ProjectId, string> = {
  reasoning: `Tiny GRPO test accuracy ${BENCHMARKS['reasoning-tiny'].methods.GRPO.test_accuracy.mean.toFixed(3)}`,
  iomt: `DQN false alarms ${BENCHMARKS.iomt.methods.DQN.false_alarms.mean.toFixed(3)} / episode`,
  glove: `DQN samples ${BENCHMARKS.glove.methods.DQN.samples.mean.toFixed(1)} vs 64 fixed`,
  agents: `IQL lost jobs ${BENCHMARKS.agents.methods.IQL.lost.mean.toFixed(2)} vs 6.74 fixed`,
  energy: `SAC energy ${BENCHMARKS.energy.methods.SAC.energy.mean.toFixed(2)} vs 16.00 fixed`,
}

export function Landing() {
  const nav = useNavigate()
  const open = (id: ProjectId) => {
    const p = PROJECTS.find((x) => x.id === id)
    if (p) nav(p.path)
  }
  return (
    <div className="landing">
      <section className="landing-copy">
        <div className="flex items-start justify-between gap-4">
          <div>
            <div className="text-[13px] font-medium">RL Nexus</div>
            <div className="text-[12px]" style={{ color: 'var(--muted)' }}>
              Roqia Benaboud · Larbi Ben M'hidi University, Algeria
            </div>
          </div>
          <button className="btn" onClick={() => nav('/profile')}>Author</button>
        </div>
        <div>
          <h1 className="m-0 text-[28px] font-medium leading-tight tracking-[-0.03em]">
            Teaching Machines to Make Better Decisions.
          </h1>
          <p className="mt-3 max-w-[46ch] text-[14px]" style={{ color: 'var(--muted)' }}>
            An interactive research laboratory exploring reinforcement learning across language models, healthcare, cybersecurity, multi-agent intelligence and sustainable IoT.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button className="btn btn-primary" onClick={() => nav('/command')}>Enter Research Lab</button>
          <button className="btn" onClick={() => nav('/arena')}>Explore Experiments</button>
          <button className="btn" onClick={() => nav('/source')}>View Source Code</button>
        </div>
        <div>
          <div className="mb-2 text-[12px]" style={{ color: 'var(--muted)' }}>
            Five experiments · seeds 7, 42, 91 · measured tables
          </div>
          <table className="project-index">
            <tbody>
              {PROJECTS.map((p) => (
                <tr key={p.id}>
                  <td>
                    <button onClick={() => nav(p.path)}>
                      <div className="flex items-baseline justify-between gap-3">
                        <span><span className="mono mr-2" style={{ color: 'var(--muted)' }}>{p.code}</span>{p.name}</span>
                        <span className="text-[12px]" style={{ color: 'var(--muted)' }}>{p.algorithms.slice(0, 2).join(', ')}</span>
                      </div>
                      <div className="mt-1 text-[12px]" style={{ color: 'var(--muted)' }}>{HEADLINES[p.id]}</div>
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      <section className="landing-stage">
        <LandingNetwork onSelect={open} />
      </section>
    </div>
  )
}
