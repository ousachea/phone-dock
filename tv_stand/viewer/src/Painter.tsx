import { useRef, useSyncExternalStore } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'

const IDLE = 1 / 15       // seconds between redraws while only the glow and the video change
const MAX_PIXELS = 4.5e6  // a full 5K window would otherwise draw 15 million pixels a frame

const sharpness = () => Math.min(devicePixelRatio, 2, Math.max(1, Math.sqrt(MAX_PIXELS / (innerWidth * innerHeight))))
const onResize = (f: () => void) => { addEventListener('resize', f); return () => removeEventListener('resize', f) }
/** canvas pixels per screen point: sharp in a small window, capped in a big one */
export const useSharpness = () => useSyncExternalStore(onResize, sharpness)

/** Draws the scene, sparing the GPU: full speed only while the camera or a part moves. */
export function Painter() {
  const seen = useRef({ sum: 0, wait: 0 })
  useFrame(({ gl, scene, camera, size, viewport }, dt) => {
    const s = seen.current
    scene.updateMatrixWorld(); camera.updateMatrixWorld()
    // a number that changes when the view turns or any part moves, fades, appears or goes
    let sum = size.width * 3 + size.height * 7 + viewport.dpr, i = 1
    for (const v of [...camera.matrixWorld.elements, ...camera.projectionMatrix.elements]) sum += v * ++i
    scene.traverseVisible(o => {
      const m = o as THREE.Mesh
      if (!m.isMesh) return
      const e = m.matrixWorld.elements
      sum += (e[0] + e[1] * 2 + e[5] * 3 + e[6] * 5 + e[12] * 7 + e[13] * 11 + e[14] * 13 + ((m.material as THREE.Material).opacity ?? 1)) * ++i
    })
    s.wait += dt
    if (Math.abs(sum - s.sum) < 1e-3 && s.wait < IDLE) return   // under a hundredth of a mm: an ease still settling
    s.sum = sum; s.wait = 0
    gl.render(scene, camera)
  }, 1)
  return null
}
