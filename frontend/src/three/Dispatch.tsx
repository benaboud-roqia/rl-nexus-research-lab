import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import { useRef } from 'react'
import type { Group } from 'three'

function Robot({ x, target, color }: { x: number; target: number; color: string }) {
  const ref = useRef<Group>(null)
  useFrame(() => {
    if (!ref.current) return
    const dest = target === 0 ? -1.4 : 1.4
    ref.current.position.x += (dest - ref.current.position.x) * 0.08
  })
  return (
    <group ref={ref} position={[x, -0.4, 0.8]}>
      <mesh>
        <boxGeometry args={[0.35, 0.28, 0.35]} />
        <meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.3} />
      </mesh>
      <mesh position={[0, 0.28, 0]}>
        <sphereGeometry args={[0.12, 16, 16]} />
        <meshStandardMaterial color="#e8edf7" />
      </mesh>
    </group>
  )
}

export function DispatchScene({
  q0,
  q1,
  a0,
  a1,
}: {
  q0: number
  q1: number
  a0: number
  a1: number
}) {
  return (
    <Canvas camera={{ position: [0, 2.6, 5], fov: 48 }}>
      <color attach="background" args={['#05070d']} />
      <ambientLight intensity={0.5} />
      <pointLight position={[2, 4, 2]} intensity={16} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.7, 0]}>
        <planeGeometry args={[8, 6]} />
        <meshStandardMaterial color="#0b1220" />
      </mesh>
      {[-1.4, 1.4].map((x, qi) => (
        <group key={x} position={[x, -0.2, -1]}>
          {Array.from({ length: qi === 0 ? q0 : q1 }).map((_, i) => (
            <mesh key={i} position={[0, i * 0.22, 0]}>
              <boxGeometry args={[0.4, 0.18, 0.4]} />
              <meshStandardMaterial color="#8B5CF6" />
            </mesh>
          ))}
        </group>
      ))}
      <mesh position={[0, -0.45, 0]}>
        <boxGeometry args={[0.5, 0.3, 0.5]} />
        <meshStandardMaterial color="#334155" />
      </mesh>
      <Robot x={-0.6} target={a0} color="#22D3EE" />
      <Robot x={0.6} target={a1} color="#10B981" />
      <OrbitControls />
    </Canvas>
  )
}
