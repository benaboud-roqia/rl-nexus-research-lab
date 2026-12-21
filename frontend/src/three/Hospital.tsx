import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import { useMemo, useRef } from 'react'
import * as THREE from 'three'

const DEVICES = [
  { name: 'ECG', pos: [-2.2, 0.4, 0.6] as const, kind: 'ecg' },
  { name: 'Wearable', pos: [-1.1, -0.6, 1.2] as const, kind: 'wear' },
  { name: 'Pump', pos: [0.2, 0.8, -0.8] as const, kind: 'pump' },
  { name: 'Gateway', pos: [1.3, 0.1, 0.4] as const, kind: 'gw' },
  { name: 'Monitor', pos: [2.3, 0.5, -0.4] as const, kind: 'srv' },
]

function Packet({ from, to, color, speed }: { from: THREE.Vector3; to: THREE.Vector3; color: string; speed: number }) {
  const ref = useRef<THREE.Mesh>(null)
  const t = useRef(Math.random())
  useFrame((_, dt) => {
    t.current = (t.current + dt * speed) % 1
    if (ref.current) ref.current.position.lerpVectors(from, to, t.current)
  })
  return (
    <mesh ref={ref}>
      <sphereGeometry args={[0.05, 10, 10]} />
      <meshStandardMaterial color={color} emissive={color} emissiveIntensity={1.2} />
    </mesh>
  )
}

export function Hospital({ status }: { status: 'normal' | 'suspicious' | 'anomaly' }) {
  const color = status === 'anomaly' ? '#ef4444' : status === 'suspicious' ? '#f59e0b' : '#10b981'
  const nodes = useMemo(() => DEVICES.map((d) => new THREE.Vector3(...d.pos)), [])
  return (
    <Canvas camera={{ position: [0, 2.4, 5.4], fov: 48 }}>
      <color attach="background" args={['#05070d']} />
      <ambientLight intensity={0.45} />
      <pointLight position={[3, 4, 2]} intensity={16} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -1.1, 0]}>
        <planeGeometry args={[10, 8]} />
        <meshStandardMaterial color="#0b1220" />
      </mesh>
      {DEVICES.map((d, i) => (
        <mesh key={d.name} position={d.pos}>
          <boxGeometry args={d.kind === 'srv' ? [0.7, 0.9, 0.5] : [0.45, 0.35, 0.35]} />
          <meshStandardMaterial color={i === 4 ? '#22D3EE' : color} emissive={color} emissiveIntensity={0.25} />
        </mesh>
      ))}
      {nodes.slice(0, -1).map((n, i) => {
        const geo = new THREE.BufferGeometry().setFromPoints([n, nodes[4]])
        return (
          <line key={i}>
            <primitive object={geo} attach="geometry" />
            <lineBasicMaterial color={color} transparent opacity={0.45} />
          </line>
        )
      })}
      {nodes.slice(0, -1).map((n, i) => (
        <Packet key={`p${i}`} from={n} to={nodes[4]} color={color} speed={0.35 + i * 0.05} />
      ))}
      <OrbitControls />
    </Canvas>
  )
}
