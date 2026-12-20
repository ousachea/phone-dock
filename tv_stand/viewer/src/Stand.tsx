import { useEffect, useMemo, useRef } from 'react'
import * as THREE from 'three'
import { createPortal, useFrame, useThree, type ThreeEvent } from '@react-three/fiber'
import { Html, Line, useGLTF } from '@react-three/drei'
import type { OrbitControls as OrbitControlsImpl } from 'three/examples/jsm/controls/OrbitControls.js'
import type { Focus, Hover, ModelData, PartInfo, PartRow } from './types'
import { heatColor, screwStress, stressFor } from './heat'
import { lineup, screwLength, toViewer } from './hardware'
import { cm, toCm } from './units'

interface Props {
  ver: string
  data: ModelData
  apart: boolean
  animOn: boolean
  tilt: number
  selected: THREE.Mesh | null
  activeScrew: number | null
  focus: Focus | null
  showScrews: boolean
  isolated: THREE.Mesh | null
  heat: boolean
  onIsolate: (m: THREE.Mesh) => void
  onHover: (h: Hover | null) => void
  onTvClick: () => void
  onSelect: (m: THREE.Mesh) => void
  onScrew: (i: number) => void
  onParts: (rows: PartRow[]) => void
}

interface Part { o: THREE.Object3D; base: THREE.Vector3; offH: THREE.Vector3; offV: THREE.Vector3; rank: number }

// assembly order (name prefix -> stage): parts arrive stage by stage, as you'd build it
const STAGES: Record<string, number> = {
  front_frame: 0, back_frame: 0, front_leg: 0, back_leg: 0, hub: 0, leg_: 0, foot_: 0, junction: 0,
  post: 1, caster: 1, shelf_rail: 2, lower_shelf: 3, tray_holder: 3, tray_rails: 3.5, tray_clips: 3.7, tray: 4, console: 5, router: 5,
  power_strip_cradle: 5, power_strip: 6, cable_channel: 6, cable_channel_cover: 7, sleeve: 6,
  cable_spine: 2, cable_spine_cover: 7, power_strip_bracket: 2, modem_bracket: 2, leg_conduit: 6, power_cord: 7, cable_clips: 7, cable_ties: 7, cable_straps: 12, pc_bracket: 8, modem: 8, itx_pc: 9,
  pull_pin: 7, crossbar: 7, lower_rail: 7, hanger: 8, tv_arm: 9, tv: 10,
}
const stageOf = (name: string) => {
  const k = Object.keys(STAGES).filter(p => name.startsWith(p)).sort((a, b) => b.length - a.length)[0]
  return k === undefined ? 5 : STAGES[k]
}

/** Clone the loaded scene and prepare it: per-part info, a tilt group at the pivot, take-apart offsets,
 *  a video screen on the TV, and the parts list. */
function prepare(src: THREE.Group, data: ModelData) {
  const root = src.clone(true)
  root.updateMatrixWorld(true)
  const { specs } = data
  const keys = Object.keys(specs)
  const counts = new Map<string, PartRow>()

  root.traverse(o => {
    const m = o as THREE.Mesh
    if (!m.isMesh) return
    const name = m.name || m.parent?.name || ''
    m.userData.name = name
    if (name === 'floor') { m.raycast = () => {}; return }   // not pickable
    m.material = (m.material as THREE.MeshStandardMaterial).clone()   // own material, so only the hovered part lights up
    const size = new THREE.Box3().setFromObject(m).getSize(new THREE.Vector3()).multiplyScalar(1000)
    const key = keys.filter(k => name.startsWith(k)).sort((a, b) => b.length - a.length)[0]   // most specific
    const [label, spec] = specs[key] ?? [name, '']
    const side = name.endsWith('_l') ? ' (left)' : name.endsWith('_r') ? ' (right)' : ''
    const pos = name.includes('caster_front') ? ', front' : name.includes('caster_back') ? ', back' : ''
    m.userData.info = { label: label + pos + side, spec: toCm(spec), size: { x: size.x, y: size.y, z: size.z },
      stress: stressFor(data.stress, name) } satisfies PartInfo
    if (name !== 'bolts' && !label.includes('(mock)')) {
      const row = counts.get(label) ?? { label, qty: 0, spec }
      row.qty += data.qty?.[name] ?? 1
      counts.set(label, row)
    }
  })

  // a group at the pivot axis, so rotating it tilts the TV and its arms together
  let tiltGroup: THREE.Group | null = null
  const tvParts = new Set<THREE.Object3D>()
  if (data.tilt) {
    tiltGroup = new THREE.Group()
    tiltGroup.position.fromArray(data.tilt.pivot)
    root.add(tiltGroup)
    tiltGroup.updateMatrixWorld(true)
    for (const n of data.tilt.parts) {
      const o = root.getObjectByName(n)
      if (o) { tiltGroup.attach(o); tvParts.add(o) }
    }
  }

  // video screen: a plane just in front of the TV's front face, parented to the TV so it tilts and moves with it
  const tv = root.getObjectByName('tv') as THREE.Mesh | undefined
  let screen: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshBasicMaterial> | null = null
  if (tv) {
    root.updateMatrixWorld(true)
    const b = new THREE.Box3().setFromObject(tv), size = b.getSize(new THREE.Vector3()), c = b.getCenter(new THREE.Vector3())
    const bezel = 0.008
    screen = new THREE.Mesh(new THREE.PlaneGeometry(size.x - 2 * bezel, size.y - 2 * bezel),
      new THREE.MeshBasicMaterial({ color: 0x111111, toneMapped: false }))
    screen.position.set(c.x, c.y, b.max.z + 0.0008)
    screen.raycast = () => {}   // hover and clicks go to the TV behind it
    screen.userData.screen = true
    root.add(screen)
    root.updateMatrixWorld(true)
    tv.attach(screen)
  }

  // take-apart: each part's assembled position and where it goes when apart
  const mid = new THREE.Box3().setFromObject(root).getCenter(new THREE.Vector3())
  const raw: { o: THREE.Object3D; off: THREE.Vector3; stage: number }[] = []
  root.traverse(o => {
    if (!(o as THREE.Mesh).isMesh || o.name === 'floor' || o.userData.screen) return
    let off: THREE.Vector3
    if (data.explode) {
      const m = data.explode[o.name]
      if (!m && o.name !== 'bolts') return
      off = m ? new THREE.Vector3(...toViewer(m)) : new THREE.Vector3()
    } else {
      off = new THREE.Box3().setFromObject(o).getCenter(new THREE.Vector3()).sub(mid).multiplyScalar(0.6)
      off.y = Math.max(off.y, 0) * 1.5
    }
    raw.push({ o, off, stage: stageOf(o.name) })
  })
  // stages -> evenly spaced ranks; each offset split into a horizontal and a vertical leg
  const ranks = [...new Set(raw.map(r => r.stage))].sort((a, b) => a - b)
  const parts: Part[] = raw.map(r => ({ o: r.o, base: r.o.position.clone(), rank: ranks.indexOf(r.stage),
    offH: new THREE.Vector3(r.off.x, 0, r.off.z), offV: new THREE.Vector3(0, r.off.y, 0) }))

  const center = new THREE.Box3().setFromObject(root).getCenter(new THREE.Vector3())
  const rows = [...counts.values()].sort((a, b) => a.label.localeCompare(b.label))
  return { root, tiltGroup, tvParts, parts, stages: Math.max(1, ranks.length), center, screen, rows, tv,
    floor: root.getObjectByName('floor'), bolts: root.getObjectByName('bolts') }
}

const ease = (t: number) => (1 - Math.cos(Math.PI * t)) / 2
const clamp01 = (t: number) => Math.min(1, Math.max(0, t))
const SCREW_MAT = new THREE.MeshStandardMaterial({ color: 0x26272a, metalness: 0.6, roughness: 0.4 })   // black oxide
const SCREW_ON = new THREE.MeshStandardMaterial({ color: 0x2a5db0, metalness: 0.4, roughness: 0.4 })     // the inspected screw
const UP = new THREE.Vector3(0, 1, 0), X = new THREE.Vector3(1, 0, 0), NO_TURN = new THREE.Quaternion()

/** A socket cap screw, head up: 13 mm head, 8 mm tall, with a 6 mm hex socket; shank Ø8 × length. */
const heatMats = new Map<string, THREE.MeshStandardMaterial>()
function ScrewModel({ len, active = false, heat }: { len: number; active?: boolean; heat?: THREE.Color }) {
  const L = len / 1000
  let mat = active ? SCREW_ON : SCREW_MAT
  if (heat && !active) {
    const k = heat.getHexString()
    if (!heatMats.has(k)) heatMats.set(k, new THREE.MeshStandardMaterial({ color: heat, metalness: 0.1, roughness: 0.6 }))
    mat = heatMats.get(k)!
  }
  return (
    <group>
      <mesh material={mat} position={[0, L / 2 + 0.004, 0]}>
        <cylinderGeometry args={[0.0065, 0.0065, 0.008, 24]} />
      </mesh>
      <mesh position={[0, L / 2 + 0.0081, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[0.0035, 6]} />
        <meshBasicMaterial color="#0b0b0c" />
      </mesh>
      <mesh material={mat}>
        <cylinderGeometry args={[0.004, 0.004, L, 16]} />
      </mesh>
    </group>
  )
}

/** Width, depth and height lines with mm labels along the selected part's box. */
function Dimensions({ box }: { box: THREE.Box3 }) {
  const { min, max } = box, o = 0.015
  const lines: { a: [number, number, number]; b: [number, number, number]; text: string }[] = [
    { a: [min.x, min.y - o, max.z + o], b: [max.x, min.y - o, max.z + o], text: `W ${cm((max.x - min.x) * 1000)}` },
    { a: [max.x + o, min.y - o, min.z], b: [max.x + o, min.y - o, max.z], text: `D ${cm((max.z - min.z) * 1000)}` },
    { a: [max.x + o, min.y, max.z + o], b: [max.x + o, max.y, max.z + o], text: `H ${cm((max.y - min.y) * 1000)}` },
  ]
  return (
    <>
      {lines.map(l => (
        <group key={l.text}>
          <Line points={[l.a, l.b]} color="#c2410c" lineWidth={2} depthTest={false} renderOrder={10} />
          <Html position={l.a.map((v, i) => (v + l.b[i]) / 2) as [number, number, number]} center style={{ pointerEvents: 'none' }}>
            <span className="dim">{l.text}</span>
          </Html>
        </group>
      ))}
    </>
  )
}

export function Stand(p: Props) {
  const { ver, data, apart, animOn, tilt, selected, activeScrew, focus, showScrews, isolated } = p
  const gltf = useGLTF(`${import.meta.env.BASE_URL}models/${ver}.glb`)
  const model = useMemo(() => prepare(gltf.scene, data), [gltf, data])
  const camera = useThree(s => s.camera)
  const controls = useThree(s => s.controls) as OrbitControlsImpl | null
  const hovered = useRef<THREE.Mesh | null>(null)
  const ex = useRef({ v: 0, k: 0 })
  const fly = useRef<{ target: THREE.Vector3; pos: THREE.Vector3 } | null>(null)
  const home = useRef<{ target: THREE.Vector3; pos: THREE.Vector3 } | null>(null)
  const screws = data.screws ?? []
  const lay = useMemo(() => lineup(screws), [screws])
  const hasScrews = screws.length > 0
  // each screw: head centre and the direction it backs out, in viewer space; its lineup spot
  const screwGeo = useMemo(() => screws.map((s, i) => ({
    head: new THREE.Vector3(...toViewer(s.pos)),
    axis: new THREE.Vector3(s.axis[0], s.axis[2], -s.axis[1]).normalize(),
    L: screwLength(s.size) / 1000,
    spot: new THREE.Vector3(...lay.pos[i]),
  })), [screws, lay])
  const screwRefs = useRef<(THREE.Group | null)[]>([])

  // Assembly timeline, in build order: for each stage its parts go on, then the screws that close that
  // stage go in, before the next stage starts. A screw belongs to the last-built part it clamps; the tilt
  // screws wait for the TV (they go in once it's hung). Taking apart plays this backwards.
  const timeline = useMemo(() => {
    const rankOf = new Map(model.parts.map(q => [q.o.name, q.rank]))
    const tvRank = rankOf.get('tv') ?? 0
    const screwRank = screws.map(sc => {
      const r = Math.max(0, ...sc.clamps.map(c => rankOf.get(c) ?? 0))
      return sc.clamps.some(c => c.startsWith('tv_arm')) ? Math.max(r, tvRank) : r
    })
    const MOVE = 1, SCREW = 1.6
    const moveAt: number[] = [], screwAt: number[] = []
    let t = 0
    for (let k = 0; k < model.stages; k++) {
      moveAt[k] = t; t += MOVE
      screwAt[k] = t; if (screwRank.includes(k)) t += SCREW
    }
    // each screw's place in its stage's screwing turn, so they go in one after another
    const order = screwRank.map((r, i) => screwRank.slice(0, i).filter(x => x === r).length)
    const count = screwRank.map(r => screwRank.filter(x => x === r).length)
    return { moveAt, screwAt, screwRank, order, count, total: t, MOVE, SCREW }
  }, [model, screws])

  // stress heatmap: parts with a stress estimate take its colour, everything else goes plain grey
  useEffect(() => {
    model.root.traverse(o => {
      const m = o as THREE.Mesh
      if (!m.isMesh || m.userData.name === 'floor') return
      if (m.userData.screen) { if (p.heat) m.visible = false; else if (!isolated) m.visible = true; return }
      const mat = m.material as THREE.MeshStandardMaterial
      if (!m.userData.orig) m.userData.orig = { color: mat.color.clone(), metalness: mat.metalness, roughness: mat.roughness }
      const orig = m.userData.orig, st = (m.userData.info as PartInfo | undefined)?.stress
      if (p.heat) {
        mat.color.copy(st ? heatColor(st.util) : new THREE.Color('#c9cdd2'))
        mat.metalness = 0.05; mat.roughness = 0.65
      } else {
        mat.color.copy(orig.color); mat.metalness = orig.metalness; mat.roughness = orig.roughness
      }
    })
  }, [model, p.heat, isolated])

  useEffect(() => { p.onParts(model.rows) }, [model])   // eslint-disable-line react-hooks/exhaustive-deps

  // frame the stand once per model
  useEffect(() => {
    if (!controls) return
    const c = model.center
    controls.target.copy(c)
    camera.position.set(c.x - 1.6, c.y + 0.9, c.z + 2.4)
    controls.update()
    ex.current = { v: 0, k: 0 }
  }, [model, controls, camera])

  // video on the TV screen; plays only while animations are on
  const video = useMemo(() => {
    const v = document.createElement('video')
    v.src = `${import.meta.env.BASE_URL}media/screen.mp4`
    Object.assign(v, { muted: true, loop: true, playsInline: true, crossOrigin: 'anonymous' })
    return v
  }, [])
  useEffect(() => {
    if (!model.screen) return
    const tex = new THREE.VideoTexture(video)
    tex.colorSpace = THREE.SRGBColorSpace
    model.screen.material.map = tex
    model.screen.material.color.set(0xffffff)
    model.screen.material.needsUpdate = true
    return () => { tex.dispose() }
  }, [model, video])
  useEffect(() => {
    if (animOn) video.play().catch(() => {})   // autoplay can be refused; the screen then shows the first frame
    else video.pause()
  }, [animOn, video])
  useEffect(() => () => { video.pause(); video.removeAttribute('src'); video.load() }, [video])

  // taking apart or putting together cancels any close-up return trip (the explode moves the camera itself)
  useEffect(() => { home.current = null; fly.current = null }, [apart])

  // the moment the user grabs the view, stop any camera fly, or it would fight the drag
  useEffect(() => {
    if (!controls) return
    const stop = () => { fly.current = null }
    controls.addEventListener('start', stop)
    return () => controls.removeEventListener('start', stop)
  }, [controls])

  // close-up: fly to the focus, keeping the current viewing direction; fly back home when it clears
  useEffect(() => {
    if (!controls) return
    if (focus) {
      if (!home.current) home.current = { target: controls.target.clone(), pos: camera.position.clone() }
      const c = new THREE.Vector3(...focus.center)
      const dir = camera.position.clone().sub(controls.target).normalize()
      fly.current = { target: c, pos: c.clone().addScaledVector(dir, Math.max(focus.radius * 3.4, 0.18)) }
    } else if (home.current) {
      fly.current = home.current
      home.current = null
    }
  }, [focus, controls, camera])

  // fade everything except what's being inspected: the part, or the parts a screw clamps (and the screws)
  useEffect(() => {
    const keep = new Set<string>()
    if (activeScrew !== null && screws[activeScrew]) { screws[activeScrew].clamps.forEach(n => keep.add(n)); keep.add('bolts') }
    else if (selected) keep.add(selected.userData.name)
    model.root.traverse(o => {
      const m = o as THREE.Mesh
      if (!m.isMesh || m.userData.name === 'floor') return
      const name = m.userData.screen ? 'tv' : m.userData.name
      const faded = keep.size > 0 && !keep.has(name)
      const mat = m.material as THREE.MeshStandardMaterial
      if (mat.transparent !== faded) mat.needsUpdate = true   // switching transparency needs a new shader
      mat.transparent = faded
      mat.opacity = faded ? 0.12 : 1
      mat.depthWrite = !faded
    })
  }, [model, selected, activeScrew, screws])

  // detail view: only the isolated part is shown
  useEffect(() => {
    model.root.traverse(o => {
      const m = o as THREE.Mesh
      if (!m.isMesh) return
      const name = m.userData.screen ? 'tv' : m.userData.name
      if (isolated) m.visible = m === isolated || (!!m.userData.screen && isolated.userData.name === 'tv')
      else m.visible = name === 'bolts' ? !hasScrews && ex.current.v < 0.02 : name === 'floor' ? ex.current.v < 0.02 : true
    })
  }, [model, isolated, hasScrews])

  useFrame((_, dt) => {
    if (model.tiltGroup) model.tiltGroup.rotation.x = THREE.MathUtils.degToRad(tilt)

    const f = fly.current
    if (f && controls) {
      const k = animOn ? 1 - Math.exp(-dt * 6) : 1
      controls.target.lerp(f.target, k)
      camera.position.lerp(f.pos, k)
      if (camera.position.distanceTo(f.pos) < 0.001) fly.current = null
    }

    // e.v: 0 together .. 1 apart. x walks the assembly timeline (0 = nothing built .. total = all built).
    // Each part lines up over its joint (horizontal leg), then slides straight in (vertical leg).
    const e = ex.current, target = apart ? 1 : 0, T = timeline
    if (e.v !== target) {
      const step = Math.min(dt, 0.1) / (0.55 * T.total)
      e.v = animOn ? (target > e.v ? Math.min(target, e.v + step) : Math.max(target, e.v - step)) : target
      const k = ease(e.v)
      // pull the camera back as the parts spread, so they stay in view
      if (controls) camera.position.sub(controls.target).multiplyScalar((1 + 0.45 * k) / (1 + 0.45 * e.k)).add(controls.target)
      e.k = k
      const x = (1 - e.v) * T.total
      for (const q of model.parts) {
        const u = 1 - clamp01((x - T.moveAt[q.rank]) / T.MOVE)   // this part: 1 apart .. 0 in place
        q.o.position.copy(q.base)
          .addScaledVector(q.offH, ease(clamp01((u - 0.5) / 0.5)))
          .addScaledVector(q.offV, ease(clamp01(u / 0.5)))
      }
      if (!isolated) {
        const together = e.v < 0.02   // the floor hides while apart, so the casters stay visible
        if (model.floor) model.floor.visible = together
        if (model.bolts) model.bolts.visible = together && !hasScrews
      }
    }

    // screws, every frame (the tilt-lock screws follow the TV's tilt). Per screw st: 0 screwed in ..
    // 0.5 backed out (spinning 4 turns along its axis) .. 1 standing in the lineup.
    if (hasScrews) {
      const x = (1 - e.v) * T.total
      const tiltRad = THREE.MathUtils.degToRad(tilt), piv = data.tilt ? new THREE.Vector3(...data.tilt.pivot) : null
      screwGeo.forEach((g, i) => {
        const obj = screwRefs.current[i]
        if (!obj) return
        const local = clamp01((x - T.screwAt[T.screwRank[i]]) / T.SCREW)
        const st = 1 - clamp01((local - (T.order[i] / T.count[i]) * 0.3) / 0.7)
        const head = g.head.clone()
        if (screws[i].tilt && piv) head.sub(piv).applyAxisAngle(X, tiltRad).add(piv)
        const out = ease(clamp01(st / 0.5))
        head.addScaledVector(g.axis, out * (g.L + 0.012))
        const q = new THREE.Quaternion().setFromUnitVectors(UP, g.axis)
          .multiply(new THREE.Quaternion().setFromAxisAngle(UP, out * 8 * Math.PI))
        const placed = head.addScaledVector(g.axis, -(g.L / 2 + 0.004))   // model origin = shank centre
        if (st <= 0.5) { obj.position.copy(placed); obj.quaternion.copy(q) }
        else {
          const b = ease((st - 0.5) / 0.5)
          obj.position.lerpVectors(placed, g.spot, b)
          obj.position.y += Math.sin(Math.PI * b) * 0.12      // a small arc to and from the lineup
          obj.quaternion.slerpQuaternions(q, NO_TURN, b)
        }
      })
    }
  })

  const highlight = (m: THREE.Mesh | null) => {
    if (hovered.current === m) return
    if (hovered.current) (hovered.current.material as THREE.MeshStandardMaterial).emissive?.setHex(0x000000)
    hovered.current = m
    if (m) (m.material as THREE.MeshStandardMaterial).emissive?.setHex(0x2a5db0)
  }

  const selBox = useMemo(() => (selected ? new THREE.Box3().setFromObject(selected) : null), [selected])

  // which screw markers to show: all (toggle), or the ones on the inspected part / the inspected screw
  const markerIds = apart ? [] : screws.map((_, i) => i).filter(i =>
    showScrews || i === activeScrew || (!!selected && screws[i].clamps.includes(selected.userData.name)))
  const tvRef = useMemo(() => ({ current: model.tv ?? null }), [model])
  const marker = (i: number, at: [number, number, number]) => (
    <Html key={i} position={at} center zIndexRange={[20, 0]}
      occlude={model.tv && !isolated ? [tvRef as React.RefObject<THREE.Object3D>] : undefined}>
      <button type="button" className={'pin' + (i === activeScrew ? ' on' : '')}
        aria-label={`Screw ${i + 1}: ${screws[i].name}, ${screws[i].size}`}
        onClick={() => p.onScrew(i)}>{i + 1}</button>
    </Html>
  )
  const pivot = data.tilt?.pivot ?? [0, 0, 0]
  const fixedMarkers = markerIds.filter(i => !screws[i].tilt).map(i => marker(i, toViewer(screws[i].pos)))
  const tiltMarkers = markerIds.filter(i => screws[i].tilt).map(i => {
    const w = toViewer(screws[i].pos)
    return marker(i, [w[0] - pivot[0], w[1] - pivot[1], w[2] - pivot[2]])   // tilt group space
  })

  return (
    <>
      <primitive
        object={model.root}
        onPointerMove={(e: ThreeEvent<PointerEvent>) => {
          e.stopPropagation()
          const m = e.object as THREE.Mesh
          if (!m.userData.info) return
          highlight(m)
          p.onHover({ info: m.userData.info, x: e.nativeEvent.clientX, y: e.nativeEvent.clientY })
        }}
        onPointerOut={(e: ThreeEvent<PointerEvent>) => {
          if (e.object !== hovered.current) return
          highlight(null)
          p.onHover(null)
        }}
        onClick={(e: ThreeEvent<MouseEvent>) => {
          // a click (not a drag): the TV opens the angle panel, any other part opens inspect
          e.stopPropagation()
          if (e.delta > 5) return
          const m = e.object as THREE.Mesh
          if (!m.userData.info) return
          if (m.userData.name === 'tv' && data.tilt) p.onTvClick()
          else p.onSelect(m)
        }}
        onDoubleClick={(e: ThreeEvent<MouseEvent>) => {
          // double-click: show the part on its own, with full detail
          e.stopPropagation()
          const m = e.object as THREE.Mesh
          if (m.userData.info) p.onIsolate(m)
        }}
      />
      {fixedMarkers}
      {model.tiltGroup && tiltMarkers.length > 0 && createPortal(<>{tiltMarkers}</>, model.tiltGroup)}
      {selBox && <Dimensions box={selBox} />}

      {screws.map((s, i) => (
        <group key={i} ref={el => { screwRefs.current[i] = el }} visible={!isolated}
          onPointerMove={e => {
            e.stopPropagation()
            p.onHover({ info: { label: `${s.size} socket cap screw`, spec: toCm(`${s.name}. ${s.job}`),
              size: { x: 13, y: screwLength(s.size) + 8, z: 13 }, stress: screwStress(data.stress, s.name) }, x: e.nativeEvent.clientX, y: e.nativeEvent.clientY })
          }}
          onPointerOut={() => p.onHover(null)}
          onClick={e => { e.stopPropagation(); if (e.delta <= 5) p.onScrew(i) }}>
          <ScrewModel len={screwLength(s.size)} active={i === activeScrew}
            heat={p.heat ? heatColor(screwStress(data.stress, s.name)?.util ?? 0) : undefined} />
        </group>
      ))}
      {apart && !isolated && lay.labels.map(l => (
        <Html key={l.text} position={l.at} center style={{ pointerEvents: 'none' }}>
          <span className="lineup">{l.text}</span>
        </Html>
      ))}
    </>
  )
}
