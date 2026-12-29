import { useEffect } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import * as THREE from 'three'
import type { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { EYES, stayInside } from './Room'
import type { Spot } from './types'

type Way = 'forward' | 'back' | 'left' | 'right'
const KEYS: Record<string, Way> = { KeyW: 'forward', ArrowUp: 'forward', KeyS: 'back', ArrowDown: 'back', KeyA: 'left', ArrowLeft: 'left', KeyD: 'right', ArrowRight: 'right' }
const held = new Map<string, Way>()   // what is pressed now: key codes, and the on-screen arrows by name
const UP = new THREE.Vector3(0, 1, 0), SPEED = 1.6   // m/s

/** Walks the camera round the room while mounted; dragging looks around (the seated view in Stand.tsx). */
export function Walk({ spot, gap }: { spot: Spot; gap: number }) {
  const camera = useThree(s => s.camera), controls = useThree(s => s.controls) as unknown as OrbitControls | null
  useEffect(() => {
    const clear = () => held.clear()
    const down = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey) return clear()   // a shortcut; macOS also drops the key-up events after Cmd
      if (!KEYS[e.code] || (e.target as HTMLElement).closest?.('input, select, textarea')) return
      e.preventDefault(); held.set(e.code, KEYS[e.code])
    }
    const up = (e: KeyboardEvent) => { held.delete(e.code) }
    addEventListener('keydown', down); addEventListener('keyup', up); addEventListener('blur', clear)
    return () => { clear(); removeEventListener('keydown', down); removeEventListener('keyup', up); removeEventListener('blur', clear) }
  }, [])
  useFrame((_, dt) => {
    const on = new Set(held.values()), ahead = +on.has('forward') - +on.has('back'), across = +on.has('right') - +on.has('left')
    if (!controls || !ahead && !across) return
    controls.dispatchEvent({ type: 'start' })   // stops a camera flight, like grabbing the view does
    const look = camera.getWorldDirection(new THREE.Vector3()), right = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 0)
    const step = new THREE.Vector3().crossVectors(UP, right).multiplyScalar(ahead).addScaledVector(right, across).setY(0).setLength(SPEED * Math.min(dt, 0.05))
    camera.position.add(step)
    camera.position.y = THREE.MathUtils.damp(camera.position.y, EYES, 6, dt)
    stayInside(spot, gap, camera.position)
    controls.target.copy(camera.position).addScaledVector(look, 0.1)
  })
  return null
}

/** hold-to-walk arrows, for touch screens and the mouse */
export function WalkPad() {
  return (
    <div className="walkpad" role="group" aria-label="Walk">
      {(['forward', 'left', 'back', 'right'] as const).map(w => (
        <button key={w} type="button" className={w} aria-label={`Walk ${w}`} title={`Walk ${w}`} onContextMenu={e => e.preventDefault()}
          onPointerDown={e => { e.currentTarget.setPointerCapture(e.pointerId); held.set(w, w) }} onLostPointerCapture={() => held.delete(w)}>
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M12 19V5M6 11l6-6 6 6" /></svg>
        </button>
      ))}
    </div>
  )
}
