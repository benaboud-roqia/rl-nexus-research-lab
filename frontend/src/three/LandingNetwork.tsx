import { Canvas } from '@react-three/fiber'
import { Html, Line, OrbitControls } from '@react-three/drei'
import { useMemo, useState } from 'react'
import { PROJECTS } from '../data/projects'
import type { ProjectId } from '../types'

const CENTERS: Record<ProjectId, [number, number, number]> = {
  reasoning: [-2.2, 1.15, 0.1],
  iomt: [2.15, 1.2, -0.2],
  glove: [-2.05, -1.25, 0.25],
  agents: [2.1, -1.15, 0.05],
  energy: [0, 0.05, 0.2],
}

function Cluster({
  id,
  hover,
  onHover,
  onSelect,
}: {
  id: ProjectId
  hover: ProjectId | null
  onHover: (id: ProjectId | null) => void
  onSelect: (id: ProjectId) => void
}) {
  const project = PROJECTS.find((p) => p.id === id)!
  const nodes = useMemo(
    () =>
      Array.from({ length: 12 }, (_, i) => {
        const a = (i / 12) * Math.PI * 2
        return [Math.cos(a) * 0.62, Math.sin(a * 1.6) * 0.38, Math.sin(a) * 0.62] as [number, number, number]
      }),
    [],
  )
  const active = hover === id
  return (
    <group
      position={CENTERS[id]}
      onPointerOver={(e) => {
        e.stopPropagation()
        onHover(id)
      }}
      onPointerOut={() => onHover(null)}
      onClick={(e) => {
        e.stopPropagation()
        onSelect(id)
      }}
    >
      {nodes.map((p, i) => (
        <mesh key={i} position={p}>
          <sphereGeometry args={[active ? 0.09 : 0.065, 16, 16]} />
          <meshStandardMaterial color={project.color} emissive={project.color} emissiveIntensity={active ? 0.8 : 0.35} />
        </mesh>
      ))}
      {nodes.map((p, i) => (
        <Line key={`l${i}`} points={[p, nodes[(i + 3) % nodes.length]]} color={project.color} transparent opacity={active ? 0.95 : 0.45} />
      ))}
      <mesh>
        <sphereGeometry args={[0.08, 16, 16]} />
        <meshStandardMaterial color="#e7e4dc" />
      </mesh>
      {active && (
        <Html distanceFactor={8} position={[0, 1.05, 0]}>
          <div className="hover-card text-xs" style={{ width: 220 }}>
            <div className="font-medium">{project.name}</div>
            <div style={{ color: 'var(--muted)' }}>{project.environment}</div>
            <div className="mt-1">{project.algorithms.join(' · ')}</div>
          </div>
        </Html>
      )}
    </group>
  )
}

function Bridges({ hover }: { hover: ProjectId | null }) {
  const ids = PROJECTS.map((p) => p.id)
  return (
    <>
      {ids.map((a, i) =>
        ids.slice(i + 1).map((b) => {
          const hot = hover === a || hover === b
          return (
            <Line
              key={`${a}-${b}`}
              points={[CENTERS[a], CENTERS[b]]}
              color={hot ? '#e7e4dc' : '#6b7280'}
              transparent
              opacity={hot ? 0.8 : 0.28}
            />
          )
        }),
      )}
    </>
  )
}

export function LandingNetwork({ onSelect }: { onSelect: (id: ProjectId) => void }) {
  const [hover, setHover] = useState<ProjectId | null>(null)
  return (
    <div style={{ width: '100%', height: '100%' }}>
      <Canvas camera={{ position: [0, 0.2, 7.4], fov: 46 }} dpr={[1, 1.75]}>
        <color attach="background" args={['#10141b']} />
        <ambientLight intensity={0.85} />
        <directionalLight position={[4, 5, 3]} intensity={1.4} />
        <gridHelper args={[12, 16, '#2a3140', '#1b212c']} position={[0, -2.15, 0]} />
        <Bridges hover={hover} />
        {PROJECTS.map((p) => (
          <Cluster key={p.id} id={p.id} hover={hover} onHover={setHover} onSelect={onSelect} />
        ))}
        <OrbitControls enablePan={false} autoRotate autoRotateSpeed={0.45} />
      </Canvas>
      <div className="pointer-events-none absolute bottom-3 left-3 text-[12px]" style={{ color: '#9a958a' }}>
        Five clusters · hover to inspect · click to open
      </div>
    </div>
  )
}
