import { useMemo, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { ContactShadows } from '@react-three/drei'
import * as THREE from 'three'

// A simple living room around the stand (metres, y up, the TV faces +z).
// Walls are one-sided planes facing in, so orbiting behind one just looks through it.

const noPick = () => null
const BACK_Z = -1.5, SIDE_X = -2.6

function planks() {
  const c = document.createElement('canvas')
  c.width = c.height = 1024
  const g = c.getContext('2d')!
  const rows = 8, h = 1024 / rows
  let seed = 7
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647
  for (let r = 0; r < rows; r++) {
    let x = -rnd() * 600
    while (x < 1024) {
      const w = 380 + rnd() * 420
      const l = 52 + rnd() * 10
      g.fillStyle = `hsl(${27 + rnd() * 6}, ${38 + rnd() * 10}%, ${l}%)`
      g.fillRect(x, r * h, w, h)
      g.strokeStyle = 'rgba(70, 40, 20, .12)'
      g.lineWidth = 1.2
      for (let k = 0; k < 7; k++) {          // grain
        const y = r * h + 6 + rnd() * (h - 12)
        g.beginPath(); g.moveTo(x, y)
        g.bezierCurveTo(x + w * .3, y + (rnd() - .5) * 8, x + w * .7, y + (rnd() - .5) * 8, x + w, y + (rnd() - .5) * 4)
        g.stroke()
      }
      g.fillStyle = 'rgba(50, 28, 12, .35)'
      g.fillRect(x, r * h, 2, h)              // butt joint
      x += w
    }
    g.fillStyle = 'rgba(50, 28, 12, .4)'
    g.fillRect(0, r * h, 1024, 2)             // long joint
  }
  const t = new THREE.CanvasTexture(c)
  t.colorSpace = THREE.SRGBColorSpace
  t.wrapS = t.wrapT = THREE.RepeatWrapping
  t.repeat.set(3, 3)
  t.anisotropy = 8
  return t
}

function rugTexture() {
  const c = document.createElement('canvas')
  c.width = 512; c.height = 384
  const g = c.getContext('2d')!
  g.fillStyle = '#cfc5b4'; g.fillRect(0, 0, 512, 384)
  g.strokeStyle = '#a89a83'; g.lineWidth = 10; g.strokeRect(22, 22, 468, 340)
  g.lineWidth = 3; g.strokeRect(40, 40, 432, 304)
  const t = new THREE.CanvasTexture(c)
  t.colorSpace = THREE.SRGBColorSpace
  return t
}

/** flat: the list view, parts laid out on the floor: walls and decor step aside.
 *  wallGap: park the stand this far (m) from the back wall; without it the stand is out in the room */
export function Room({ flat = false, wallGap, wall = '#ebe4d8', animOn }: { flat?: boolean; wallGap?: number; wall?: string; animOn: boolean }) {
  const room = useRef<THREE.Group>(null)
  const roomZ = wallGap === undefined ? 0 : -BACK_Z - wallGap
  const back = useRef<THREE.Group>(null), backDecor = useRef<THREE.Group>(null), side = useRef<THREE.Group>(null)
  const floorTex = useMemo(planks, [])
  const rugTex = useMemo(rugTexture, [])
  useFrame(({ camera }, dt) => {
    const g = room.current!   // the room moves, not the stand, so the camera stays on the stand
    g.position.z = animOn ? THREE.MathUtils.damp(g.position.z, roomZ, 4, dt) : roomZ
    // orbiting outside a wall: the wall already turns see-through, so hide everything on it too
    const inFront = camera.position.z > BACK_Z + g.position.z
    if (back.current) back.current.visible = inFront && !flat
    if (backDecor.current) backDecor.current.visible = inFront && camera.position.x > SIDE_X && !flat
    if (side.current) side.current.visible = camera.position.x > SIDE_X && !flat
  })
  return (
    <>
    <ContactShadows position={[0, 0.004, 0]} scale={4} blur={2.4} far={1.4} opacity={0.45} resolution={512} />
    <group ref={room}>
      {/* floor */}
      <mesh rotation-x={-Math.PI / 2} position={[0, -0.001, 0]} raycast={noPick}>
        <planeGeometry args={[9, 9]} />
        <meshStandardMaterial map={floorTex} roughness={0.55} />
      </mesh>
      {/* rug under the stand */}
      <mesh rotation-x={-Math.PI / 2} position={[0, 0.002, 0.15]} raycast={noPick}>
        <planeGeometry args={[2.4, 1.8]} />
        <meshStandardMaterial map={rugTex} roughness={1} />
      </mesh>

      <group ref={back}>
      {/* back wall with skirting and a picture */}
      <mesh position={[0, 1.4, -1.5]} raycast={noPick}>
        <planeGeometry args={[9, 2.8]} />
        <meshStandardMaterial color={wall} roughness={0.95} />
      </mesh>
      <mesh position={[0, 0.05, -1.49]} raycast={noPick}>
        <boxGeometry args={[9, 0.1, 0.02]} />
        <meshStandardMaterial color="#f7f5f0" roughness={0.6} />
      </mesh>
      <group position={[1.65, 1.45, -1.48]}>
        <mesh raycast={noPick}><boxGeometry args={[0.62, 0.82, 0.03]} /><meshStandardMaterial color="#2c2a28" roughness={0.5} /></mesh>
        <mesh position={[0, 0, 0.016]} raycast={noPick}><planeGeometry args={[0.52, 0.72]} /><meshStandardMaterial color="#d9c7a8" roughness={0.9} /></mesh>
        <mesh position={[0.04, -0.05, 0.017]} raycast={noPick}><circleGeometry args={[0.16, 40]} /><meshStandardMaterial color="#c0673f" roughness={0.9} /></mesh>
      </group>

      </group>
      <group ref={side}>
      {/* side wall with a window */}
      <mesh position={[-2.6, 1.4, 1.5]} rotation-y={Math.PI / 2} raycast={noPick}>
        <planeGeometry args={[6, 2.8]} />
        <meshStandardMaterial color={wall} roughness={0.95} />
      </mesh>
      <mesh position={[-2.59, 0.05, 1.5]} rotation-y={Math.PI / 2} raycast={noPick}>
        <boxGeometry args={[6, 0.1, 0.02]} />
        <meshStandardMaterial color="#f7f5f0" roughness={0.6} />
      </mesh>
      <group position={[-2.58, 1.5, 0.6]} rotation-y={Math.PI / 2}>
        <mesh raycast={noPick}><boxGeometry args={[1.3, 1.5, 0.04]} /><meshStandardMaterial color="#f7f5f0" roughness={0.5} /></mesh>
        <mesh position={[0, 0, 0.021]} raycast={noPick}>
          <planeGeometry args={[1.18, 1.38]} />
          <meshStandardMaterial color="#cfe3f2" emissive="#dcecf7" emissiveIntensity={0.9} roughness={0.2} />
        </mesh>
        <mesh position={[0, 0, 0.03]} raycast={noPick}><boxGeometry args={[0.04, 1.38, 0.02]} /><meshStandardMaterial color="#f7f5f0" /></mesh>
        <mesh position={[0, 0, 0.03]} raycast={noPick}><boxGeometry args={[1.18, 0.04, 0.02]} /><meshStandardMaterial color="#f7f5f0" /></mesh>
      </group>
      
      </group>
      <directionalLight position={[-4, 3, 0.6]} intensity={0.8} color="#fff6e8" />
      <group ref={backDecor}>
      {/* plant in the corner */}
      <group position={[-2.05, 0, -1.05]}>
        <mesh position={[0, 0.2, 0]} raycast={noPick}>
          <cylinderGeometry args={[0.17, 0.13, 0.4, 32]} />
          <meshStandardMaterial color="#d8d2c8" roughness={0.8} />
        </mesh>
        {[[0, 0.75, 0, 0.3], [0.15, 0.95, 0.05, 0.22], [-0.14, 1.0, -0.04, 0.22], [0.02, 1.2, 0.02, 0.18], [-0.08, 0.6, 0.12, 0.2]].map(([x, y, z, r], i) => (
          <mesh key={i} position={[x, y, z]} raycast={noPick}>
            <icosahedronGeometry args={[r, 1]} />
            <meshStandardMaterial color={i % 2 ? '#4d7a45' : '#3f6b3a'} roughness={0.8} flatShading />
          </mesh>
        ))}
        <mesh position={[0, 0.5, 0]} raycast={noPick}><cylinderGeometry args={[0.015, 0.02, 0.3, 8]} /><meshStandardMaterial color="#5b4630" /></mesh>
      </group>

      {/* floor lamp on the right */}
      <group position={[1.75, 0, -1.0]}>
        <mesh position={[0, 0.015, 0]} raycast={noPick}><cylinderGeometry args={[0.16, 0.16, 0.03, 32]} /><meshStandardMaterial color="#2c2a28" metalness={0.6} roughness={0.4} /></mesh>
        <mesh position={[0, 0.8, 0]} raycast={noPick}><cylinderGeometry args={[0.012, 0.012, 1.55, 12]} /><meshStandardMaterial color="#2c2a28" metalness={0.6} roughness={0.4} /></mesh>
        <mesh position={[0, 1.6, 0]} raycast={noPick}>
          <cylinderGeometry args={[0.15, 0.22, 0.28, 32, 1, true]} />
          <meshStandardMaterial color="#f3ead8" emissive="#ffd9a0" emissiveIntensity={0.7} side={THREE.DoubleSide} />
        </mesh>
        <pointLight position={[0, 1.5, 0]} intensity={1.2} distance={4} color="#ffcf8f" />
      </group>
      </group>
    </group>
    </>
  )
}
