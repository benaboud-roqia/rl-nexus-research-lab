import { Canvas } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import { useState } from 'react'

const SENSORS = [
  { id: 'emg', label: 'EMG sensor (synthetic proxy only)', pos: [0, 0.15, 0.22] as const },
  { id: 'temp', label: 'Temperature sensor', pos: [0.18, 0.05, 0.18] as const },
  { id: 'p1', label: 'Pressure sensor 1', pos: [-0.22, 0.55, 0.08] as const },
  { id: 'p2', label: 'Pressure sensor 2', pos: [0.0, 0.72, 0.08] as const },
  { id: 'p3', label: 'Pressure sensor 3', pos: [0.22, 0.58, 0.08] as const },
  { id: 'imu', label: 'Motion sensor', pos: [0, -0.05, 0.2] as const },
  { id: 'esp', label: 'ESP32 microcontroller', pos: [0, -0.35, 0.12] as const },
  { id: 'bat', label: 'Battery module', pos: [0.28, -0.38, 0.05] as const },
]

function Finger({ x, h }: { x: number; h: number }) {
  return (
    <mesh position={[x, 0.35 + h / 2, 0]}>
      <capsuleGeometry args={[0.07, h, 6, 12]} />
      <meshStandardMaterial color="#1f2a44" />
    </mesh>
  )
}

export function GloveScene({
  active,
  onSelect,
}: {
  active: string | null
  onSelect: (id: string, label: string) => void
}) {
  const [hover, setHover] = useState<string | null>(null)
  return (
    <Canvas camera={{ position: [0, 0.4, 2.6], fov: 45 }}>
      <color attach="background" args={['#05070d']} />
      <ambientLight intensity={0.55} />
      <pointLight position={[2, 2, 2]} intensity={14} color="#10B981" />
      <mesh position={[0, 0, 0]}>
        <boxGeometry args={[0.7, 0.7, 0.22]} />
        <meshStandardMaterial color="#162033" />
      </mesh>
      <Finger x={-0.24} h={0.42} />
      <Finger x={-0.08} h={0.55} />
      <Finger x={0.08} h={0.5} />
      <Finger x={0.24} h={0.38} />
      <mesh position={[-0.42, 0.05, 0.05]} rotation={[0, 0, 0.7]}>
        <capsuleGeometry args={[0.07, 0.28, 6, 12]} />
        <meshStandardMaterial color="#1f2a44" />
      </mesh>
      {SENSORS.map((s) => (
        <mesh
          key={s.id}
          position={s.pos}
          onPointerOver={() => setHover(s.id)}
          onPointerOut={() => setHover(null)}
          onClick={() => onSelect(s.id, s.label)}
        >
          <sphereGeometry args={[hover === s.id || active === s.id ? 0.055 : 0.04, 16, 16]} />
          <meshStandardMaterial
            color={active === s.id ? '#22D3EE' : '#10B981'}
            emissive={active === s.id ? '#22D3EE' : '#10B981'}
            emissiveIntensity={0.9}
          />
        </mesh>
      ))}
      <OrbitControls />
    </Canvas>
  )
}
