import { useEffect, useRef } from 'react'

interface Props {
  range: { min: number; max: number }
  tilt: number
  animOn: boolean
  onTilt: (deg: number) => void
  onClose: () => void
}

const label = (d: number) => (d > 0 ? `${d}° down` : d < 0 ? `${-d}° up` : '0° straight')

export function TiltPanel({ range, tilt, animOn, onTilt, onClose }: Props) {
  const slider = useRef<HTMLInputElement>(null)
  const stopDemo = useRef<() => void>(() => {})

  useEffect(() => { slider.current?.focus() }, [])
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose() }
    addEventListener('keydown', onKey)
    return () => { removeEventListener('keydown', onKey); stopDemo.current() }
  }, [onClose])

  const demo = () => {
    stopDemo.current()
    const keys = [0, range.max, range.min, 0]
    if (!animOn) {
      // animations off: step through the positions without motion
      const timers = keys.slice(1).map((d, i) => setTimeout(() => onTilt(d), i * 1500))
      stopDemo.current = () => timers.forEach(clearTimeout)
      return
    }
    // 0 -> max down -> max up -> 0 over 6 s
    const start = performance.now()
    let raf = 0
    const tick = (now: number) => {
      const t = (now - start) / 6000
      if (t >= 1) { onTilt(0); return }
      const seg = Math.min(2, Math.floor(t * 3)), f = t * 3 - seg
      onTilt(keys[seg] + (keys[seg + 1] - keys[seg]) * (1 - Math.cos(Math.PI * f)) / 2)
      raf = requestAnimationFrame(tick)
    }
    raf = requestAnimationFrame(tick)
    stopDemo.current = () => cancelAnimationFrame(raf)
  }

  const set = (d: number) => { stopDemo.current(); onTilt(d) }
  const shown = Math.round(tilt)

  return (
    <section className="tilt" aria-labelledby="tilt-h">
      <button type="button" className="close" aria-label="Close" onClick={onClose}>×</button>
      <h2 id="tilt-h">Adjust the TV angle</h2>
      <div className="row">
        <label htmlFor="tilt-r" className="sr-only">TV tilt</label>
        <input id="tilt-r" ref={slider} type="range" min={range.min} max={range.max} step={1} value={shown}
          onChange={e => set(+e.target.value)} />
        <output htmlFor="tilt-r">{label(shown)}</output>
      </div>
      <div className="row">
        <button type="button" onClick={demo}>Show me</button>
        <button type="button" onClick={() => set(0)}>Straight</button>
      </div>
      <ol>
        <li>On each TV arm, loosen the <b>lock screw</b> (the lower screw, in the curved slot) about one turn with the 6 mm Allen key. Leave the pivot screw above it alone.</li>
        <li>Hold the TV by its sides and tilt it. It pivots at its centre, so it stays balanced.</li>
        <li>Set both sides to the same angle, from {-range.min}° up to {range.max}° down.</li>
        <li>Tighten both lock screws.</li>
      </ol>
    </section>
  )
}
