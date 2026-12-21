import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import { useRef } from 'react'
import * as THREE from 'three'

function Link({ power }: { power: number }) {
  const ref = useRef<THREE.Mesh>(null)
  const t = useRef(0)
  useFrame((_, dt) => {
    t.current = (t.current + dt * (0.2 + power)) % 1
    if (ref.current) {
      ref.current.position.set(-2 + 4 * t.current, 0.4 + Math.sin(t.current * Math.PI) * 0.4, 0)
      const s = 0.05 + power * 0.08
      ref.current.scale.setScalar(s / 0.05)
    }
  })
  return (
    <mesh ref={ref}>
      <sphereGeometry args={[0.05, 10, 10]} />
      <meshStandardMaterial color="#22D3EE" emissive="#22D3EE" emissiveIntensity={1.4} />
    </mesh>
  )
}

export function CityScene({ power, queue }: { power: number; queue: number }) {
  return (
    <Canvas camera={{ position: [0, 2.8, 6], fov: 46 }}>
      <color attach="background" args={['#05070d']} />
      <ambientLight intensity={0.45} />
      <pointLight position={[3, 5, 2]} intensity={18} color="#8B5CF6" />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.8, 0]}>
        <planeGeometry args={[12, 8]} />
        <meshStandardMaterial color="#0b1220" />
      </mesh>
      {[-2.4, -1.2, 0, 1.2, 2.4].map((x, i) => (
        <mesh key={x} position={[x, -0.2 + (i % 2) * 0.3, -1.2]}>
          <boxGeometry args={[0.6, 1.2 + (i % 3) * 0.4, 0.6]} />
          <meshStandardMaterial color="#152038" />
        </mesh>
      ))}
      <mesh position={[-2, 0.1, 0.8]}>
        <cylinderGeometry args={[0.08, 0.08, 0.8, 12]} />
        <meshStandardMaterial color="#10B981" />
      </mesh>
      <mesh position={[2, 0.2, 0.8]}>
        <boxGeometry args={[0.5, 0.7, 0.5]} />
        <meshStandardMaterial color="#22D3EE" />
      </mesh>
      <mesh position={[0, -0.55, 1.4]}>
        <boxGeometry args={[0.3, 0.15 + queue * 0.2, 0.3]} />
        <meshStandardMaterial color="#8B5CF6" />
      </mesh>
      <Link power={power} />
      <OrbitControls />
    </Canvas>
  )
}
