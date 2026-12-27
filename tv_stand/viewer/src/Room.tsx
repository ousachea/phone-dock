import { useLayoutEffect, useMemo, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'
import { hash, noise, veneer } from './wood'
import { hills } from './screens'

// A simple living room around the stand (metres, y up, the TV faces +z).
// Walls are one-sided planes facing in, so orbiting behind one just looks through it.

const noPick = () => null
const BACK_Z = -1.5, SIDE_X = -2.6

function canvasTexture(w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, colour = true) {
  const c = document.createElement('canvas')
  c.width = w; c.height = h
  draw(c.getContext('2d')!)
  const t = new THREE.CanvasTexture(c)
  if (colour) t.colorSpace = THREE.SRGBColorSpace
  t.wrapS = t.wrapT = THREE.RepeatWrapping
  t.anisotropy = 16
  return t
}

/** oak boards 15 cm wide, each cut from another spot of the veneer; the texture covers 2.4 x 2.4 m */
function planks() {
  const oak = veneer('oak').image as HTMLCanvasElement
  const t = canvasTexture(2048, 2048, g => {
    const rows = 16, h = 2048 / rows
    for (let r = 0; r < rows; r++) {
      const start = hash(r, 1) * 1000
      for (let k = 0, x = start - 2048; x < 2048; k++) {      // drawn once more to the left, so the texture tiles
        const w = [1100, 948][k % 2], id = k % 2
        g.drawImage(oak, 0, hash(r, id + 5) * 760, 1024, 256, x, r * h, w, h)
        g.fillStyle = `rgba(${hash(r, id + 9) > 0.5 ? '60,32,12' : '255,226,180'},${hash(r, id + 13) * 0.2})`; g.fillRect(x, r * h, w, h)
        g.fillStyle = 'rgba(35,20,10,.75)'; g.fillRect(x, r * h, 2, h)
        x += w
      }
      g.fillStyle = 'rgba(35,20,10,.7)'; g.fillRect(0, r * h, 2048, 2)
    }
  })
  t.repeat.set(9 / 2.4, 9 / 2.4)
  return t
}

/** flat-woven wool with a border */
function rugTexture() {
  return canvasTexture(1200, 900, g => {
    g.fillStyle = '#b9ad9a'; g.fillRect(0, 0, 1200, 900)
    g.strokeStyle = '#6f6557'; g.lineWidth = 22; g.strokeRect(52, 52, 1096, 796)
    g.lineWidth = 6; g.strokeRect(92, 92, 1016, 716)
    for (let y = 0; y < 900; y += 3) for (let x = 0; x < 1200; x += 4) {   // stitches
      const k = hash(x, y)
      g.fillStyle = k > 0.5 ? `rgba(255,248,235,${(k - 0.5) * 0.22})` : `rgba(40,30,20,${(0.5 - k) * 0.3})`
      g.fillRect(x + (y % 2) * 2, y, 3, 2)
    }
  })
}

/** the slight unevenness a paint roller leaves; covers 1 x 1 m */
function plaster() {
  const t = canvasTexture(512, 512, g => {
    const img = g.createImageData(512, 512)
    for (let i = 0; i < 512 * 512; i++) {
      const x = i % 512, y = i >> 9
      img.data.set([0, 0, 0].fill(90 + noise(x / 5, y / 5) * 80 + noise(x / 2, y / 2) * 50), i * 4); img.data[i * 4 + 3] = 255
    }
    g.putImageData(img, 0, 0)
  }, false)
  t.wrapS = t.wrapT = THREE.MirroredRepeatWrapping
  t.repeat.set(9, 2.8)
  return t
}

const print = () => canvasTexture(520, 720, g => {
  hills(g, 520, 720, ['#d8c3a0', '#e6cfae', '#e2ae84'], ['#b9785a', '#8c5546', '#533a3c'], 23)
  g.fillStyle = '#c9603c'; g.beginPath(); g.arc(330, 230, 74, 0, 7); g.fill()
})

/** One leaf, 1 long and folded a little along its middle; it grows from the origin along +y. */
function leaf() {
  const g = new THREE.PlaneGeometry(1, 1, 6, 10), p = g.attributes.position
  for (let i = 0; i < p.count; i++) {
    const v = p.getY(i) + 0.5, w = 0.52 * Math.pow(Math.sin(Math.PI * Math.min(0.985, 0.04 + v * 0.95)), 0.75), x = p.getX(i) * w
    p.setXYZ(i, x, v, Math.abs(x) * 0.35 - v * v * 0.28)
  }
  g.computeVertexNormals()
  return g
}

/** A rubber plant: three stems with leaves turning round them. */
function Plant() {
  const leaves = useRef<THREE.InstancedMesh>(null)
  const geo = useMemo(leaf, []), COUNT = 48
  useLayoutEffect(() => {
    const o = new THREE.Object3D(), c = new THREE.Color()
    o.rotation.order = 'YXZ'
    for (let i = 0; i < COUNT; i++) {
      const stem = i % 3, k = Math.floor(i / 3) / 15, a = i * 2.4
      const y = 0.5 + k * (0.75 + stem * 0.14), out = (y - 0.38) * 0.13
      o.position.set(Math.cos(stem * 2.1) * out + Math.sin(a) * 0.012, y, Math.sin(stem * 2.1) * out + Math.cos(a) * 0.012)
      o.rotation.set(1.25 - k * 0.75 + hash(i, 2) * 0.25, a, (hash(i, 3) - 0.5) * 0.4)
      o.scale.setScalar(0.3 - k * 0.12 + hash(i, 4) * 0.04)
      o.updateMatrix(); leaves.current!.setMatrixAt(i, o.matrix)
      leaves.current!.setColorAt(i, c.setHSL(0.29 + hash(i, 5) * 0.04, 0.38, 0.16 + hash(i, 6) * 0.08 + k * 0.05))
    }
    leaves.current!.instanceMatrix.needsUpdate = true
  }, [])
  return (
    <group position={[-2.05, 0, -1.02]}>
      <mesh position={[0, 0.19, 0]} raycast={noPick}><cylinderGeometry args={[0.18, 0.13, 0.38, 48]} /><meshStandardMaterial color="#c9c2b6" roughness={0.75} /></mesh>
      <mesh position={[0, 0.381, 0]} rotation-x={-Math.PI / 2} raycast={noPick}><circleGeometry args={[0.165, 32]} /><meshStandardMaterial color="#2b2019" roughness={1} /></mesh>
      {[0, 1, 2].map(s => {
        const h = 0.87 + s * 0.14, tilt = Math.atan(0.13)
        return <mesh key={s} position={[Math.cos(s * 2.1) * h * 0.065, 0.38 + h / 2, Math.sin(s * 2.1) * h * 0.065]} rotation={[Math.sin(s * 2.1) * tilt, 0, -Math.cos(s * 2.1) * tilt]} raycast={noPick}>
          <cylinderGeometry args={[0.005, 0.01, h, 8]} /><meshStandardMaterial color="#5b4630" roughness={0.9} /></mesh>
      })}
      <instancedMesh ref={leaves} args={[geo, undefined, COUNT]} raycast={noPick} frustumCulled={false}>
        <meshStandardMaterial roughness={0.42} side={THREE.DoubleSide} />
      </instancedMesh>
    </group>
  )
}

/** flat: the list view, parts laid out on the floor: walls and decor step aside.
 *  wallGap: park the stand this far (m) from the back wall; without it the stand is out in the room */
export function Room({ flat = false, wallGap, wall = '#ebe4d8', animOn }: { flat?: boolean; wallGap?: number; wall?: string; animOn: boolean }) {
  const room = useRef<THREE.Group>(null)
  const roomZ = wallGap === undefined ? 0 : -BACK_Z - wallGap
  const back = useRef<THREE.Group>(null), backDecor = useRef<THREE.Group>(null), side = useRef<THREE.Group>(null)
  const floorTex = useMemo(planks, [])
  const rugTex = useMemo(rugTexture, [])
  const wallTex = useMemo(plaster, [])
  const art = useMemo(print, [])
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
    <group ref={room}>
      {/* floor */}
      <mesh rotation-x={-Math.PI / 2} position={[0, -0.001, 0]} raycast={noPick}>
        <planeGeometry args={[9, 9]} />
        <meshStandardMaterial map={floorTex} bumpMap={floorTex} bumpScale={0.6} roughness={0.42} />
      </mesh>
      {/* rug under the stand */}
      <mesh rotation-x={-Math.PI / 2} position={[0, 0.002, 0.15]} raycast={noPick}>
        <planeGeometry args={[2.4, 1.8]} />
        <meshStandardMaterial map={rugTex} bumpMap={rugTex} bumpScale={2} roughness={1} />
      </mesh>

      <group ref={back}>
      {/* back wall with skirting and a picture */}
      <mesh position={[0, 1.4, -1.5]} raycast={noPick}>
        <planeGeometry args={[9, 2.8]} />
        <meshStandardMaterial color={wall} bumpMap={wallTex} bumpScale={0.5} roughness={0.92} />
      </mesh>
      <mesh position={[0, 0.05, -1.49]} raycast={noPick}>
        <boxGeometry args={[9, 0.1, 0.02]} />
        <meshStandardMaterial color="#f7f5f0" roughness={0.6} />
      </mesh>
      <group position={[1.65, 1.45, -1.48]}>
        <mesh raycast={noPick}><boxGeometry args={[0.62, 0.82, 0.03]} /><meshStandardMaterial color="#1c1a19" roughness={0.45} /></mesh>
        <mesh position={[0, 0, 0.016]} raycast={noPick}><planeGeometry args={[0.57, 0.77]} /><meshStandardMaterial color="#e8e4da" roughness={0.9} /></mesh>
        <mesh position={[0, 0, 0.018]} raycast={noPick}><planeGeometry args={[0.39, 0.54]} /><meshStandardMaterial map={art} roughness={0.8} /></mesh>
      </group>

      </group>
      <group ref={side}>
      {/* side wall with a window */}
      <mesh position={[-2.6, 1.4, 1.5]} rotation-y={Math.PI / 2} raycast={noPick}>
        <planeGeometry args={[6, 2.8]} />
        <meshStandardMaterial color={wall} bumpMap={wallTex} bumpScale={0.5} roughness={0.92} />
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
      {/* warm daylight from the window side */}
      <directionalLight position={[-4, 3, 2.2]} intensity={1.5} color="#ffe3bd" />
      <group ref={backDecor}>
      <Plant />

      {/* floor lamp on the right */}
      <group position={[1.75, 0, -1.0]}>
        <mesh position={[0, 0.015, 0]} raycast={noPick}><cylinderGeometry args={[0.16, 0.16, 0.03, 32]} /><meshStandardMaterial color="#2c2a28" metalness={0.6} roughness={0.4} /></mesh>
        <mesh position={[0, 0.8, 0]} raycast={noPick}><cylinderGeometry args={[0.012, 0.012, 1.55, 12]} /><meshStandardMaterial color="#2c2a28" metalness={0.6} roughness={0.4} /></mesh>
        <mesh position={[0, 1.6, 0]} raycast={noPick}>
          <cylinderGeometry args={[0.15, 0.22, 0.28, 32, 1, true]} />
          <meshStandardMaterial color="#f3ead8" emissive="#ffb866" emissiveIntensity={0.85} side={THREE.DoubleSide} />
        </mesh>
        <pointLight position={[0, 1.5, 0]} intensity={1.6} distance={4} color="#ffb765" />
      </group>
      </group>
    </group>
    </>
  )
}
