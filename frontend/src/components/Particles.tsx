import { useEffect, useRef } from 'react'

export function Particles() {
  const ref = useRef<HTMLCanvasElement>(null)
  useEffect(() => {
    const canvas = ref.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    if (!ctx) return
    let w = (canvas.width = window.innerWidth)
    let h = (canvas.height = window.innerHeight)
    const mouse = { x: w / 2, y: h / 2 }
    const dots = Array.from({ length: 70 }, () => ({
      x: Math.random() * w,
      y: Math.random() * h,
      vx: (Math.random() - 0.5) * 0.3,
      vy: (Math.random() - 0.5) * 0.3,
    }))
    const onMove = (e: MouseEvent) => {
      mouse.x = e.clientX
      mouse.y = e.clientY
    }
    const onResize = () => {
      w = canvas.width = window.innerWidth
      h = canvas.height = window.innerHeight
    }
    window.addEventListener('mousemove', onMove)
    window.addEventListener('resize', onResize)
    let raf = 0
    const tick = () => {
      ctx.clearRect(0, 0, w, h)
      for (const d of dots) {
        const dx = mouse.x - d.x
        const dy = mouse.y - d.y
        const dist = Math.hypot(dx, dy) + 0.001
        d.vx += (dx / dist) * 0.01
        d.vy += (dy / dist) * 0.01
        d.vx *= 0.96
        d.vy *= 0.96
        d.x += d.vx
        d.y += d.vy
        ctx.fillStyle = 'rgba(139,92,246,0.55)'
        ctx.beginPath()
        ctx.arc(d.x, d.y, 1.4, 0, Math.PI * 2)
        ctx.fill()
      }
      raf = requestAnimationFrame(tick)
    }
    tick()
    return () => {
      cancelAnimationFrame(raf)
      window.removeEventListener('mousemove', onMove)
      window.removeEventListener('resize', onResize)
    }
  }, [])
  return <canvas ref={ref} className="pointer-events-none fixed inset-0 z-0 opacity-70" />
}
