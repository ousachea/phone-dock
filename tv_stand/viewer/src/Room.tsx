import { createContext, useContext, useEffect, useMemo, useRef, type ReactNode } from 'react'
import type { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { useFrame, useThree } from '@react-three/fiber'
import * as THREE from 'three'
import { RoundedBox } from '@react-three/drei'
import { hash, noise, veneer } from './wood'
import { hills } from './screens'
import { Cozy, Prints } from './Cozy'
import type { Spot } from './types'

// One 4.2 x 8.4 m room (7 x 14 floor tiles) for the desk and the TV stand (metres, y up), with a bathroom taken out of the end behind the desk. In the room's own frame x runs across it from the
// middle, z goes into it from the desk's wall. The model being looked at stays at the origin, facing +z: the room moves round it.

const noPick = () => null
/** after dark: the walls lose the daylight bounced onto them */
const Night = createContext(false)
const W = 4.2, H = 3, BATH = [3.1, 2]      // width and height; the bathroom behind the desk's wall, across x along the room
const D = 8.4 - BATH[1]                  // from the desk's wall to the window
const PASS = BATH[0] - W / 2             // x where the bathroom ends and the passage beside it starts
const BATH_X = (PASS - W / 2) / 2         // the middle of the bathroom, and of the desk's wall
const DESK_X = BATH_X + 0.25, TV_AT = 1.3   // the desk's middle, a little right of its wall's; the stand's place along the right wall
// a house pillar on each side wall, 8.5 in wide and standing out 1.75 in: 5 floor tiles (3 m) from the bathroom wall to its near edge
const PILLAR = [0.216, 0.0445], PILLAR_AT = 5 * 0.6 + PILLAR[0] / 2
const BED_AT = PILLAR_AT   // the bed's middle, centred on the pillar
export const SHELF_GAP = 0.1   // the headboard shelf's middle off the left wall: half its 20 cm. It stands flush, the pillar in its cut-out
const BED_X = 1 + 0.1 + SHELF_GAP - W / 2   // the bed's middle across the room, its head against the shelf
const RACK_AT = BED_AT + 1.75   // the clothes rack, against the left wall between the bed and the window
const DRY_X = -0.95   // the drying rack, against the window's wall: half beside the window, half in front of it
const MAKEUP_X = 0.45   // the makeup table, under the window between the drying rack and the door: daylight on the face
/** a place in the room; rack2: the second clothes rack, against the right wall and facing the first */
type Place = Spot | 'rack2'
/** where a model stands in the room, its origin `gap` off the wall behind it */
const pose = (spot: Place, gap: number) => spot === 'desk' ? new THREE.Matrix4().setPosition(DESK_X, 0, gap)
  : spot === 'dry' || spot === 'makeup' ? new THREE.Matrix4().makeRotationY(Math.PI).setPosition(spot === 'dry' ? DRY_X : MAKEUP_X, 0, D - gap)
  : spot === 'rack' || spot === 'bed' ? new THREE.Matrix4().makeRotationY(Math.PI / 2).setPosition(gap - W / 2, 0, spot === 'bed' ? BED_AT : RACK_AT) : new THREE.Matrix4().makeRotationY(-Math.PI / 2).setPosition(W / 2 - gap, 0, spot === 'rack2' ? RACK_AT : TV_AT)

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

/** polished white marble tiles, 60 x 60 cm with 3 mm joints; the texture covers 4 x 4 of them */
function floorTiles() {
  return canvasTexture(2048, 2048, g => {
    const img = g.createImageData(2048, 2048), px = new Uint32Array(img.data.buffer)
    for (let i = 0; i < px.length; i++) {
      const x = i % 2048, y = i >> 11, a = x >> 9, b = y >> 9
      if (Math.min(x % 512, 511 - x % 512, y % 512, 511 - y % 512) < 1.8) { px[i] = 0xff8a8d90; continue }
      const u = x + a * 700 + b * 90, v = y + b * 900 + a * 130   // each tile cut from another spot of the stone
      const wx = u + (noise(u / 90, v / 90) - 0.5) * 170, wy = v + (noise(u / 90 + 50, v / 90) - 0.5) * 170   // bends the veins
      const vein = (s: number, w: number) => Math.max(0, 1 - Math.abs(noise(wx / s + 9, (wy + wx * 0.6) / s) - 0.5) / w)   // a thin line where the noise crosses its middle
      const soft = noise(u / 120 + 7, v / 120), k = (soft - 0.5) * 12 - vein(230, 0.035) * 62 * soft - vein(95, 0.03) * 26 * (1 - soft) - vein(230, 0.2) * 12
      px[i] = 0xff000000 | (218 + k) << 16 | (219 + k) << 8 | (219 + k * 1.03)
    }
    g.putImageData(img, 0, 0)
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
  return t
}

const print = () => canvasTexture(520, 720, g => {
  hills(g, 520, 720, ['#d8c3a0', '#e6cfae', '#e2ae84'], ['#b9785a', '#8c5546', '#533a3c'], 23)
  g.fillStyle = '#c9603c'; g.beginPath(); g.arc(330, 230, 74, 0, 7); g.fill()
})

/** the bathroom's name and size, written on its floor */
const bathLabel = () => canvasTexture(1024, 640, g => {
  g.fillStyle = '#4a5361'; g.textAlign = 'center'; g.font = '600 92px system-ui, sans-serif'; g.fillText('Bathroom', 512, 320)
  g.font = '500 56px system-ui, sans-serif'; g.fillText(`${BATH[0]} × ${BATH[1]} m`, 512, 405)
})

const RUG = [1.9, 1]
/** the window after dark: a moon and stars */
const nightSky = () => canvasTexture(790, 690, g => {
  const sky = g.createLinearGradient(0, 0, 0, 690)
  sky.addColorStop(0, '#0a1430'); sky.addColorStop(1, '#2b3f6b')
  g.fillStyle = sky; g.fillRect(0, 0, 790, 690)
  g.fillStyle = '#dfe8ff'
  for (let i = 0; i < 70; i++) { g.globalAlpha = 0.3 + hash(i, 3) * 0.6; g.beginPath(); g.arc(hash(i, 1) * 790, hash(i, 2) * 560, 0.8 + hash(i, 4) * 1.4, 0, 7); g.fill() }
  g.globalAlpha = 1; g.fillStyle = '#f6f1dc'; g.beginPath(); g.arc(590, 170, 44, 0, 7); g.fill()
})
/** the rug under the desk: a light blue weave with a paler band just inside its edge */
const rugWeave = () => canvasTexture(1520, 800, g => {
  const img = g.createImageData(1520, 800)
  for (let i = 0; i < 1520 * 800; i++) {
    const x = i % 1520, y = Math.floor(i / 1520), edge = Math.min(x, 1519 - x, y, 799 - y), band = edge > 40 && edge < 56 ? 22 : 0
    const k = ((x >> 2) + (y >> 2)) % 2 * 9 + (noise(x / 3, y / 3) - 0.5) * 26 + (noise(x / 90, y / 90) - 0.5) * 12 + band
    img.data.set([158 + k, 190 + k, 216 + k, 255], i * 4)
  }
  g.putImageData(img, 0, 0)
})

const tiled = (t: THREE.Texture, u: number, v: number) => { const c = t.clone(); c.repeat.set(u, v); return c }

/** A wall w wide with its skirting board, facing +z. lift: light bounced off the rest of the room, more for a wall the sun misses */
function Wall({ w, color, bump, lift = 0.14 }: { w: number; color: string; bump: THREE.Texture; lift?: number }) {
  const map = useMemo(() => tiled(bump, w, H), [bump, w]), night = useContext(Night)
  return (
    <>
      <mesh position={[0, H / 2, 0]} raycast={noPick}>
        <planeGeometry args={[w, H]} />
        <meshStandardMaterial color={color} emissive={color} emissiveIntensity={night ? 0.012 : lift} bumpMap={map} bumpScale={0.5} roughness={0.92} />
      </mesh>
      <mesh position={[0, 0.05, 0.005]} raycast={noPick}>
        <boxGeometry args={[w, 0.1, 0.02]} />
        <meshStandardMaterial color="#f7f5f0" roughness={0.6} />
      </mesh>
    </>
  )
}

/** A closed 72 cm door in its frame, on a wall facing +z. */
function Door() {
  return (
    <>
      <mesh position={[0, 1.04, 0.01]} raycast={noPick}><boxGeometry args={[0.86, 2.08, 0.04]} /><meshStandardMaterial color="#f7f5f0" roughness={0.6} /></mesh>
      <mesh position={[0, 1, 0.025]} raycast={noPick}><boxGeometry args={[0.72, 2, 0.03]} /><meshStandardMaterial color="#b98f62" roughness={0.6} /></mesh>
      <mesh position={[-0.29, 1, 0.065]} raycast={noPick}><boxGeometry args={[0.12, 0.018, 0.05]} /><meshStandardMaterial color="#9a9da2" metalness={0.8} roughness={0.3} /></mesh>
    </>
  )
}

/** the camera when lying in bed, propped up on the pillows and facing the TV stand, for a model `gap` off its wall at `spot` */
export function bedView(spot: Spot, gap: number) {
  const m = pose(spot, gap).invert(), pos = new THREE.Vector3(BED_X - 0.7, 0.98, BED_AT)
  const target = new THREE.Vector3(W / 2, 0.95, TV_AT).sub(pos).setLength(0.1).add(pos)   // just in front of the eyes: a drag looks around
  return { pos: pos.applyMatrix4(m), target: target.applyMatrix4(m) }
}

export const EYES = 1.6   // eye height of someone 170 cm tall
/** standing on the free floor at the foot of the bed, facing the model */
export function walkView(spot: Spot, gap: number) {
  const pos = new THREE.Vector3(1, EYES, 4.9).applyMatrix4(pose(spot, gap).invert())
  return { pos, target: new THREE.Vector3(0, 1, 0).sub(pos).setLength(0.1).add(pos) }
}
/** keeps someone walking (at p, in the model's frame) 20 cm off the walls of the room and of the passage beside the bathroom.
 *  shortcut: furniture does not stop them, add its outlines here if walking through it bothers anyone */
export function stayInside(spot: Spot, gap: number, p: THREE.Vector3) {
  const m = pose(spot, gap), { clamp } = THREE.MathUtils, off = 0.2, near = 0.15   // near: a little less, so rounding never flips a side
  p.applyMatrix4(m)
  p.x = clamp(p.x, p.z < near ? PASS + off : off - W / 2, W / 2 - off)
  p.z = clamp(p.z, p.x > PASS + near ? off - BATH[1] : off, D - off)
  p.applyMatrix4(m.invert())
}

/** the same paint and skirting board as the wall it stands on; x: its middle along that wall */
function Pillar({ x, bump, lift = 0.14 }: { x: number; bump: THREE.Texture; lift?: number }) {
  const [w, d] = PILLAR, map = useMemo(() => tiled(bump, w, H), [bump, w]), night = useContext(Night)
  return (
    <group position={[x, 0, d / 2]}>
      <mesh position={[0, H / 2, 0]} raycast={noPick}><boxGeometry args={[w, H, d]} /><meshStandardMaterial color="#f0e2c2" emissive="#f0e2c2" emissiveIntensity={night ? 0.012 : lift} bumpMap={map} bumpScale={0.5} roughness={0.92} /></mesh>
      <mesh position={[0, 0.05, 0.0075]} raycast={noPick}><boxGeometry args={[w + 0.03, 0.1, d + 0.015]} /><meshStandardMaterial color="#f7f5f0" roughness={0.6} /></mesh>
    </group>
  )
}

/** A 1.8 x 2 m bed behind the chair, its head towards the left wall as seen from the chair, against the headboard shelf (its own model); drawn with the head at +x. */
function Bed() {
  const block = (size: [number, number, number], at: [number, number, number], r: number, color: string, tilt = 0) =>
    <RoundedBox args={size} radius={r} smoothness={4} position={at} rotation-z={tilt}><meshStandardMaterial color={color} roughness={0.95} /></RoundedBox>
  return (
    <group position={[BED_X, 0, BED_AT]} rotation-y={Math.PI}>
      {[-0.85, 0.85].flatMap(x => [-0.75, 0.75].map(z => <mesh key={`${x}${z}`} position={[x, 0.05, z]} raycast={noPick}><cylinderGeometry args={[0.025, 0.02, 0.1, 16]} /><meshStandardMaterial color="#3a2f26" roughness={0.6} /></mesh>))}
      {block([2, 0.2, 1.8], [0, 0.19, 0], 0.03, '#a89c8b')}
      {block([1.98, 0.24, 1.78], [0, 0.4, 0], 0.07, '#f4f1ea')}
      {block([1.42, 0.3, 1.86], [-0.3, 0.4, 0], 0.06, '#7f8d9b')}
      {block([0.24, 0.32, 1.865], [0.33, 0.4, 0], 0.06, '#e9e4da')}
      {[-0.43, 0.43].map(z => <group key={z} position={[0, 0, z]}>{block([0.44, 0.15, 0.7], [0.74, 0.6, 0], 0.07, '#fbf9f4', 0.22)}</group>)}
    </group>
  )
}

const SHELF = [1.05, 0.45, 1.8], BAYS = [0.08, 0.42, 0.76, 1.1, 1.44]   // 1.75 x 0.75 floor tiles, and the height of each board
/** rows of books, drawn in one go */
function books() {
  const colors = ['#2f4858', '#8c3b2e', '#d9c7a3', '#3f5b46', '#c98a3a', '#ece6d8', '#52405e', '#1f2a38', '#a9b4b8']
  const at: THREE.Matrix4[] = []
  BAYS.slice(1).forEach((y, b) => {
    const end = SHELF[0] / 2 - 0.04 - hash(b, 77) * 0.3   // each row stops somewhere else
    for (let x = -SHELF[0] / 2 + 0.03, i = 0; ; i++) {
      const t = 0.018 + hash(i, b) * 0.03, h = 0.2 + hash(i, b + 20) * 0.08, d = 0.15 + hash(i, b + 40) * 0.06
      if (x + t > end) break
      at.push(new THREE.Matrix4().makeScale(t - 0.0015, h, d).setPosition(x + t / 2, y + 0.009 + h / 2, 0.38 - d / 2))
      x += t
    }
  })
  const m = new THREE.InstancedMesh(new THREE.BoxGeometry(), new THREE.MeshStandardMaterial({ roughness: 0.75 }), at.length)
  at.forEach((a, i) => { m.setMatrixAt(i, a); m.setColorAt(i, new THREE.Color(colors[Math.floor(hash(i, 5) * colors.length)])) })
  m.raycast = noPick
  return m
}

/** A walnut bookshelf in the corner left of the desk, its back on the left wall. */
function Bookshelf() {
  const row = useMemo(books, []), [w, d, h] = SHELF
  const board = (len: number, deep: number, at: [number, number, number], up = false, thick = 0.018) =>
    <mesh key={at.join()} position={at} rotation-z={up ? Math.PI / 2 : 0} raycast={noPick}><boxGeometry args={[len, thick, deep]} /><meshStandardMaterial map={veneer('walnut')} roughness={0.55} /></mesh>
  return (
    <group position={[0.015 - W / 2, 0, 0.015 + w / 2]} rotation-y={Math.PI / 2}>{/* 15 mm: the skirting boards */}
      {[-1, 1].map(k => board(h, d, [k * (w / 2 - 0.009), h / 2, d / 2], true))}
      {[...BAYS, h - 0.009].map(y => board(w - 0.036, d - 0.008, [0, y, d / 2]))}
      <mesh position={[0, h / 2 + 0.035, 0.004]} raycast={noPick}><boxGeometry args={[w - 0.036, h - 0.09, 0.006]} /><meshStandardMaterial map={veneer('walnut')} color="#b8aca4" roughness={0.7} /></mesh>
      <mesh position={[0, 0.035, d - 0.05]} raycast={noPick}><boxGeometry args={[w - 0.036, 0.07, 0.018]} /><meshStandardMaterial color="#2c1d14" roughness={0.7} /></mesh>
      {[-0.25, 0.25].map(x => <RoundedBox key={x} args={[0.44, 0.25, 0.36]} radius={0.015} position={[x, 0.215, 0.23]} raycast={noPick}><meshStandardMaterial color="#b9ad98" roughness={0.95} /></RoundedBox>)}
      <primitive object={row} />
    </group>
  )
}

/** A closed white cabinet on casters with two large openings in its top, 1.125 x 0.8 floor tiles, between the bookshelf and the bed. */
function Cabinet() {
  const w = 0.675, d = 0.48, h = 0.525, low = 0.075   // low: the body's underside, on 60 mm wheels
  const top = useMemo(() => {
    const rect = (x: number, a: number, b: number) => [[-a, -b], [a, -b], [a, b], [-a, b]].map(([u, v]) => new THREE.Vector2(x + u, d / 2 + v))
    const s = new THREE.Shape(rect(0, w / 2, d / 2))
    s.holes = [-0.164, 0.164].map(x => new THREE.Path(rect(x, 0.15, 0.21)))
    return new THREE.ExtrudeGeometry(s, { depth: 0.022, bevelEnabled: false })
  }, [])
  const mid = (h + low - 0.022) / 2, tall = h - low - 0.022
  const box = (size: [number, number, number], at: [number, number, number], color = '#f1f0ec') =>
    <mesh key={at.join()} position={at} raycast={noPick}><boxGeometry args={size} /><meshStandardMaterial color={color} roughness={0.45} /></mesh>
  return (
    <group position={[0.015 - W / 2, 0, 0.025 + SHELF[0] + w / 2]} rotation-y={Math.PI / 2}>
      {[-1, 1].flatMap(k => [0.06, d - 0.07].map(z => <group key={`${k}${z}`} position={[k * (w / 2 - 0.06), 0, z]}>
        <mesh position={[0, 0.03, 0]} rotation-z={Math.PI / 2} raycast={noPick}><cylinderGeometry args={[0.03, 0.03, 0.022, 24]} /><meshStandardMaterial color="#2a2b2e" roughness={0.6} /></mesh>
        {box([0.034, 0.03, 0.036], [0, 0.058, 0.008], '#8d9196')}
      </group>))}
      <mesh geometry={top} position={[0, h, 0]} rotation-x={Math.PI / 2} raycast={noPick}><meshStandardMaterial color="#f1f0ec" roughness={0.45} /></mesh>
      {[0.009, d - 0.009].map(z => box([w, tall, 0.018], [0, mid, z]))}
      {[-1, 1].map(k => box([0.018, tall, d - 0.036], [k * (w / 2 - 0.009), mid, d / 2]))}
      {box([0.018, tall, d - 0.036], [0, mid, d / 2], '#6f7072')}
      {/* the inside, darker as little light gets in: no shadows are drawn */}
      <mesh position={[0, mid + 0.009, d / 2]} raycast={noPick}><boxGeometry args={[w - 0.038, tall - 0.018, d - 0.038]} /><meshStandardMaterial color="#5c5d5f" roughness={1} side={THREE.BackSide} /></mesh>
      {box([w - 0.036, 0.018, d - 0.036], [0, low + 0.009, d / 2])}
    </group>
  )
}

/** flat: the list view, parts laid out on a bare floor.
 *  night: moonlight, the glow of the screens and a dimmed warm light instead of daylight.
 *  spot, gap: the model at the origin and how far (m) it stands off its wall. others: the models in the background */
export function Room({ flat = false, spot, gap, others, animOn, onBed, night }: { night: boolean; flat?: boolean; spot: Spot; gap: number; others: { spot: Place; gap: number; node: ReactNode }[]; animOn: boolean; onBed: () => void }) {
  const room = useRef<THREE.Group>(null), back = useRef<THREE.Group>(null), left = useRef<THREE.Group>(null), right = useRef<THREE.Group>(null), far = useRef<THREE.Group>(null)
  const bed = useRef<THREE.Group>(null), shelf = useRef<THREE.Group>(null), bath = useRef<THREE.Group>(null), passage = useRef<THREE.Group>(null), passEnd = useRef<THREE.Group>(null)
  const ceiling = useRef<THREE.Mesh>(null)
  const now = useRef<{ spot: Spot; gap: number } | null>(null)
  const [floorTex, bareTex] = useMemo(() => { const t = floorTiles(), f = tiled(t, 8.4 / 2.4, W / 2.4); f.offset.y = 2 - W / 2.4; return [f, tiled(t, 9 / 2.4, 9 / 2.4)] }, [])
  const wallTex = useMemo(plaster, [])
  const art = useMemo(print, []), label = useMemo(bathLabel, []), rug = useMemo(rugWeave, []), sky = useMemo(nightSky, [])
  const camera = useThree(s => s.camera), controls = useThree(s => s.controls) as unknown as OrbitControls | null
  const place = (s: Spot, g: number) => { now.current = { spot: s, gap: g }; pose(s, g).invert().decompose(room.current!.position, room.current!.quaternion, new THREE.Vector3()) }
  // going to the other end of the room: the origin moves there, so carry the camera over and the view stays the same
  useEffect(() => {
    const was = now.current
    if (was?.spot === spot) return
    if (was && controls) {
      const m = pose(spot, gap).invert().multiply(pose(was.spot, was.gap))
      camera.position.applyMatrix4(m); controls.target.applyMatrix4(m); controls.update()
    }
    place(spot, gap)
  }, [spot, gap, camera, controls])   // eslint-disable-line react-hooks/exhaustive-deps
  const eye = useMemo(() => new THREE.Vector3(), [])
  useFrame((_, dt) => {
    const at = now.current
    if (!at) return
    if (at.spot === spot && at.gap !== gap) place(spot, animOn && Math.abs(at.gap - gap) > 1e-4 ? THREE.MathUtils.damp(at.gap, gap, 4, dt) : gap)   // the room moves, not the model, so the camera stays on it
    // seen from outside, a wall steps aside with everything on it
    room.current!.updateMatrixWorld()
    const { x, y, z } = room.current!.worldToLocal(eye.copy(camera.position))
    room.current!.visible = !flat
    back.current!.visible = z > 0; far.current!.visible = z < D
    left.current!.visible = x > -W / 2; right.current!.visible = x < W / 2
    ceiling.current!.visible = y < H
    // looking level at the stand, or at the rack from across the bed: the bed and the chair would be in the way
    const chair = spot !== 'desk' && room.current!.getObjectByName('chair'), over = spot !== 'bed' && (spot === 'desk' || spot === 'rack' && z > BED_AT + 0.9 || y > 1.35 || x < -1 && Math.abs(z - BED_AT) < 1)   // but not when seen from the bed; the headboard shelf is always shown without it
    if (bed.current) bed.current.visible = over
    if (chair) chair.visible = over || spot !== 'stand'
    const rack2 = room.current!.getObjectByName('rack2')
    if (rack2) rack2.visible = x < W / 2 && !(x > W / 2 - 0.6 && Math.abs(z - RACK_AT) < 0.65)   // not from inside it, or through the wall behind it
    if (shelf.current) shelf.current.visible = x > -W / 2 || z > 2   // from outside beside the desk it would hide the desk
    bath.current!.visible = z > 0   // from behind the desk its walls would cover the cables
    passage.current!.visible = x > PASS; passEnd.current!.visible = z > -BATH[1]
  })
  return (
    <Night.Provider value={night}>
    {flat && <mesh rotation-x={-Math.PI / 2} position={[0, -0.001, 0]} raycast={noPick}>
      <planeGeometry args={[9, 9]} />
      <meshStandardMaterial map={bareTex} roughness={0.16} />
    </mesh>}
    {/* daylight from the window: behind the desk chair, on the right of the TV stand, on the left of the rack and the headboard shelf */}
    <directionalLight position={spot === 'desk' ? [-1.5, 3, 4] : [spot === 'stand' ? 4 : -4, 3, 2.2]} intensity={night ? 0.16 : 1.5} color={night ? '#8fabe6' : '#ffe3bd'} />
    <group ref={room}>
      {/* always there, so switching does not rebuild every material. shortcut: the screens' glow stays when they are hidden, pass that in if it ever looks wrong */}
      <pointLight position={[DESK_X, 1.3, 0.75]} intensity={night ? 1.1 : 0} distance={4.5} color="#9dbaff" />
      <pointLight position={[0.2, 2.3, 3.6]} intensity={night ? 1.9 : 0} distance={8} color="#ffb877" />
      {/* the light strip under the headboard's upper deck */}
      {[-0.6, 0, 0.6].map(z => <pointLight key={z} position={[0.2 - W / 2, 0.74, BED_AT + z]} intensity={night && gap < 1 ? 0.16 : 0} distance={2.6} color="#ffab5e" />)}
      {night && gap < 1 && <mesh name="strip" position={[SHELF_GAP - 0.062 - W / 2 + 0.124, 0.8365, BED_AT]} raycast={noPick}><boxGeometry args={[0.012, 0.004, 1.7]} /><meshBasicMaterial color="#ffd9a0" /></mesh>}
      <mesh rotation={[-Math.PI / 2, 0, Math.PI / 2]} position={[0, -0.001, D - 4.2]} raycast={noPick}>
        <planeGeometry args={[8.4, W]} />
        <meshStandardMaterial map={floorTex} roughness={0.16} />
      </mesh>
      <mesh ref={ceiling} rotation-x={Math.PI / 2} position={[0, H, D - 4.2]} raycast={noPick}>
        <planeGeometry args={[W, 8.4]} />
        <meshStandardMaterial color="#f4f1ea" roughness={1} />
      </mesh>

      <group ref={back}>
        <group position={[BATH_X, 0, 0]}><Wall w={BATH[0]} color="#f0e2c2" bump={wallTex} /></group>
      </group>
      <group ref={left} position={[-W / 2, 0, D / 2]} rotation-y={Math.PI / 2}><Wall w={D} color="#f0e2c2" bump={wallTex} />
        <Pillar x={D / 2 - PILLAR_AT} bump={wallTex} />
        <group position={[D / 2 - 2.6, 1.45, 0.02]}>{/* beside the pillar */}
          <mesh raycast={noPick}><boxGeometry args={[0.62, 0.82, 0.03]} /><meshStandardMaterial color="#1c1a19" roughness={0.45} /></mesh>
          <mesh position={[0, 0, 0.016]} raycast={noPick}><planeGeometry args={[0.57, 0.77]} /><meshStandardMaterial color="#e8e4da" roughness={0.9} /></mesh>
          <mesh position={[0, 0, 0.018]} raycast={noPick}><planeGeometry args={[0.39, 0.54]} /><meshStandardMaterial map={art} roughness={0.8} /></mesh>
        </group>
      </group>
      <group ref={right} position={[W / 2, 0, D - 4.2]} rotation-y={-Math.PI / 2}><Wall w={8.4} color="#f0e2c2" bump={wallTex} lift={0.34} />
        <Pillar x={PILLAR_AT - (D - 4.2)} bump={wallTex} lift={0.34} />
        <group position={[2.55 - (D - 4.2), 1.6, 0]}><Prints /></group>
      </group>
      <group ref={far} position={[0, 0, D]} rotation-y={Math.PI}>
        <Wall w={W} color="#f0e2c2" bump={wallTex} />
        {/* a door beside the window, straight across from the front door */}
        <group position={[-(PASS + W / 2) / 2, 0, 0]}><Door /></group>
        <group position={[0, 1.55, 0.02]}>
          <mesh raycast={noPick}><boxGeometry args={[1.7, 1.5, 0.04]} /><meshStandardMaterial color="#f7f5f0" roughness={0.5} /></mesh>
          <mesh position={[0, 0, 0.021]} raycast={noPick}>
            <planeGeometry args={[1.58, 1.38]} />
            {night ? <meshBasicMaterial key="night" map={sky} /> : <meshStandardMaterial key="day" color="#cfe3f2" emissive="#dcecf7" emissiveIntensity={0.9} roughness={0.2} />}
          </mesh>
          <mesh position={[0, 0, 0.03]} raycast={noPick}><boxGeometry args={[0.04, 1.38, 0.02]} /><meshStandardMaterial color="#f7f5f0" /></mesh>
          <mesh position={[0, 0, 0.03]} raycast={noPick}><boxGeometry args={[1.58, 0.04, 0.02]} /><meshStandardMaterial color="#f7f5f0" /></mesh>
        </group>
      </group>
      {/* the bathroom: its walls, seen from above, and its door in the passage; the front door is at the passage's end */}
      <group ref={bath} position={[BATH_X, 0, -BATH[1] / 2]}>
        <mesh rotation-x={-Math.PI / 2} position={[0, 0.003, 0]} raycast={noPick}><planeGeometry args={BATH as [number, number]} /><meshStandardMaterial map={label} transparent roughness={0.5} /></mesh>
        <group position={[0, 0, -BATH[1] / 2]}><Wall w={BATH[0]} color="#f0e2c2" bump={wallTex} /></group>
        {[-1, 1].map(k => <group key={k} position={[k * BATH[0] / 2, 0, 0]} rotation-y={-k * Math.PI / 2}><Wall w={BATH[1]} color="#f0e2c2" bump={wallTex} /></group>)}
      </group>
      <group ref={passage} position={[PASS, 0, -BATH[1] / 2]} rotation-y={Math.PI / 2}>
        <Wall w={BATH[1]} color="#f0e2c2" bump={wallTex} />
        <Door />
      </group>
      <group ref={passEnd} position={[(PASS + W / 2) / 2, 0, -BATH[1]]}><Wall w={W / 2 - PASS} color="#f0e2c2" bump={wallTex} /><Door /></group>
      {gap < 1 && <><Cozy w={W} end={D} bed={BED_AT} night={night} /><group ref={bed}
        onPointerMove={e => { if (bed.current!.visible) { e.stopPropagation(); document.body.style.cursor = 'pointer' } }} onPointerOut={() => { document.body.style.cursor = '' }}
        onClick={e => { if (bed.current!.visible) { e.stopPropagation(); if (e.delta <= 5) onBed() } }}><Bed /></group><group ref={shelf} name="bookshelf"><Bookshelf /><Cabinet /></group>
        {/* drawn flat; its back edge meets the skirting board */}
        <mesh name="rug" rotation-x={-Math.PI / 2} position={[DESK_X, 0.001, 0.02 + RUG[1] / 2]} raycast={noPick}><planeGeometry args={RUG as [number, number]} /><meshStandardMaterial map={rug} roughness={1} /></mesh></>   /* out of the way while something is taken apart */}
      {others.map(o => <group key={o.spot} name={o.spot} matrix={pose(o.spot, o.gap)} matrixAutoUpdate={false}>{o.node}</group>)}
    </group>
    </Night.Provider>
  )
}
