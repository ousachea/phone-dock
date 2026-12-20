import { Suspense, useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import * as THREE from 'three'
import { Canvas, useThree } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import { HEAT_GRADIENT, heatColor, stressText } from './heat'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { Stand } from './Stand'
import { TiltPanel } from './TiltPanel'
import { InspectPanel } from './InspectPanel'
import { PartsList } from './PartsList'
import { lineup, toViewer } from './hardware'
import { cm, toCm } from './units'
import { VERSIONS, type Focus, type Hover, type ModelData, type PartInfo, type PartRow, type Stress } from './types'

/** Metal needs something to reflect, or it renders near-black. Built locally, so no HDR download. */
function RoomEnv() {
  const { gl, scene } = useThree()
  useEffect(() => {
    const pmrem = new THREE.PMREMGenerator(gl)
    const tex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture
    scene.environment = tex
    return () => { scene.environment = null; tex.dispose(); pmrem.dispose() }
  }, [gl, scene])
  return null
}

/** ?debug in the URL exposes the scene for automated checks (window.__viewer). */
function DebugHook() {
  const { scene, camera, controls } = useThree()
  useEffect(() => {
    if (new URLSearchParams(location.search).has('debug')) Object.assign(window, { __viewer: { scene, camera, controls } })
  }, [scene, camera, controls])
  return null
}

function initialAnim() {
  const saved = localStorage.getItem('tvstand-anim')
  return saved !== null ? saved === 'on' : !matchMedia('(prefers-reduced-motion: reduce)').matches
}


export default function App() {
  const [ver, setVer] = useState<string>(VERSIONS[0])
  const [raw, setData] = useState<ModelData | null>(null)
  const [hIdx, setHIdx] = useState(0)
  const hset = raw?.heights?.[hIdx]
  const data = useMemo(() => (raw && hset ? { ...raw, screws: hset.screws } : raw), [raw, hset])
  const [error, setError] = useState<string | null>(null)
  const [animOn, setAnimOn] = useState(initialAnim)
  const [apart, setApart] = useState(false)
  const [tilt, setTilt] = useState(0)
  const [tiltOpen, setTiltOpen] = useState(false)
  const [hover, setHover] = useState<Hover | null>(null)
  const [selected, setSelected] = useState<THREE.Mesh | null>(null)
  const [activeScrew, setActiveScrew] = useState<number | null>(null)
  const [focus, setFocus] = useState<Focus | null>(null)
  const [isolated, setIsolated] = useState<THREE.Mesh | null>(null)
  const [showScrews, setShowScrews] = useState(false)
  const [rows, setRows] = useState<PartRow[]>([])
  const [heat, setHeat] = useState(false)
  const [listOpen, setListOpen] = useState(true)
  const tipRef = useRef<HTMLDivElement>(null)
  const screws = data?.screws ?? []

  const closeInspect = useCallback(() => { setSelected(null); setActiveScrew(null); setFocus(null); setIsolated(null) }, [])

  useEffect(() => {
    let live = true
    setData(null); setHIdx(0); setError(null); setTilt(0); setTiltOpen(false); setHover(null); closeInspect()
    fetch(`${import.meta.env.BASE_URL}models/${ver}.json`)
      .then(r => { if (!r.ok) throw new Error(`${r.status} loading ${ver}.json`); return r.json() })
      .then((d: ModelData) => { if (live) setData(d) })
      .catch((e: Error) => { if (live) setError(e.message) })
    return () => { live = false }
  }, [ver, closeInspect])

  useEffect(() => { localStorage.setItem('tvstand-anim', animOn ? 'on' : 'off') }, [animOn])

  // keep the tooltip on screen
  useLayoutEffect(() => {
    const el = tipRef.current
    if (!el || !hover) return
    el.style.left = Math.min(hover.x + 16, innerWidth - el.offsetWidth - 8) + 'px'
    el.style.top = Math.min(hover.y + 16, innerHeight - el.offsetHeight - 8) + 'px'
  }, [hover])

  const selectPart = (m: THREE.Mesh) => {
    const b = new THREE.Box3().setFromObject(m)
    setSelected(m); setActiveScrew(null)
    setFocus({ center: b.getCenter(new THREE.Vector3()).toArray(), radius: b.getSize(new THREE.Vector3()).length() / 2 })
  }
  const selectScrew = (i: number) => {
    setActiveScrew(i)
    setFocus({ center: apart ? lineup(screws).pos[i] : toViewer(screws[i].pos), radius: 0.05 })
  }
  const backToPart = () => { if (selected) selectPart(selected) }
  const isolatePart = (m: THREE.Mesh) => { selectPart(m); setIsolated(m); setHover(null) }
  const showAll = () => { setIsolated(null); if (selected) selectPart(selected) }
  const toggleApart = () => { closeInspect(); setApart(a => !a); setListOpen(true) }

  // a part name (e.g. "front_frame_l") -> its label, as in the tooltip
  const partLabel = (name: string) => {
    const specs = data?.specs ?? {}
    const key = Object.keys(specs).filter(k => name.startsWith(k)).sort((a, b) => b.length - a.length)[0]
    const side = name.endsWith('_l') ? ' (left)' : name.endsWith('_r') ? ' (right)' : ''
    return (specs[key]?.[0] ?? name) + side
  }
  const inspecting = !!selected || activeScrew !== null

  return (
    <>
      <Canvas camera={{ fov: 35, near: 0.005, far: 50 }} dpr={[1, 2]} onPointerMissed={() => setHover(null)}>
        <color attach="background" args={['#eef1f5']} />
        <RoomEnv />
        <DebugHook />
        <hemisphereLight args={['#ffffff', '#8a8f99', 2.2]} />
        <directionalLight position={[2, 4, 3]} intensity={2.5} />
        <OrbitControls makeDefault enableDamping={animOn} />
        <Suspense fallback={null}>
          {data && (
            <Stand key={hset?.file ?? ver} ver={hset?.file ?? ver} data={data} apart={apart} animOn={animOn} tilt={tilt}
              selected={selected} activeScrew={activeScrew} focus={focus} showScrews={showScrews}
              isolated={isolated} onIsolate={isolatePart} heat={heat && !!data.stress}
              onHover={setHover} onTvClick={() => setTiltOpen(true)} onSelect={selectPart} onScrew={selectScrew}
              onParts={setRows} />
          )}
        </Suspense>
      </Canvas>

      <header className="bar">
        <label htmlFor="ver">Version</label>
        <select id="ver" value={ver} onChange={e => setVer(e.target.value)}>
          {VERSIONS.map(v => <option key={v} value={v}>{v}{v === VERSIONS[0] ? ' (latest)' : ''}</option>)}
        </select>
        {data && rows.length > 0 && (
          <span className="stats" aria-label="Build totals">
            <b>{rows.reduce((n, r) => n + r.qty, 0)}</b> parts
            {screws.length > 0 && <> · <b>{screws.length}</b> screws ({new Set(screws.map(sc => sc.size)).size} sizes) · {data.tools ?? '1 Allen key'}</>}
          </span>
        )}
        {!data && !error && <span className="status">Loading…</span>}
        {raw?.heights && (
          <>
            <label htmlFor="height">TV height</label>
            <select id="height" value={hIdx} onChange={e => { closeInspect(); setHIdx(+e.target.value) }}>
              {raw.heights.map((h, i) => <option key={h.file} value={i}>{h.label}</option>)}
            </select>
          </>
        )}
        {error && <span className="status error" role="alert">Couldn't load {ver}: {error}</span>}
      </header>

      {hover && (
        <div ref={tipRef} className="tip" role="status" aria-live="polite">
          <b>{hover.info.label}</b>{hover.info.spec}
          <div className="size">Size: {cm(hover.info.size.x)} W × {cm(hover.info.size.z)} D × {cm(hover.info.size.y)} H</div>
          {heat && hover.info.stress && (
            <div className="size"><b>Stress:</b> {stressText(hover.info.stress)}{hover.info.stress.where && hover.info.stress.where !== '-' ? `, at ${hover.info.stress.where}` : ''}. {hover.info.stress.how}</div>
          )}
        </div>
      )}

      {inspecting ? (
        <InspectPanel part={selected?.userData.info as PartInfo ?? null} partName={selected?.userData.name ?? null}
          screws={screws} activeScrew={activeScrew} partLabel={partLabel} isolated={!!isolated} rows={rows}
          onScrew={selectScrew} onBack={backToPart} onClose={closeInspect} onShowAll={showAll} onIsolate={() => selected && isolatePart(selected)} />
      ) : apart && listOpen && (
        <PartsList rows={rows} screws={screws} boltsSpec={data?.specs.bolts ? toCm(data.specs.bolts[1]) : null}
          onScrew={selectScrew} onClose={() => setListOpen(false)} />
      )}

      {tiltOpen && data?.tilt && (
        <TiltPanel range={data.tilt} tilt={tilt} animOn={animOn} onTilt={setTilt} onClose={() => setTiltOpen(false)} />
      )}

      {heat && data?.stress && <HeatLegend data={data} />}

      <div className="actions">
        {apart && !listOpen && <button type="button" onClick={() => setListOpen(true)}>Parts list</button>}
        {screws.length > 0 && !apart && (
          <button type="button" aria-pressed={showScrews} onClick={() => setShowScrews(s => !s)}>
            Screw points: {showScrews ? 'shown' : 'hidden'}
          </button>
        )}
        <button type="button" className="primary" aria-pressed={apart} onClick={toggleApart}>
          {apart ? 'Put together' : 'Take apart'}
        </button>
        {data?.stress && (
          <button type="button" aria-pressed={heat} onClick={() => setHeat(h => !h)}>
            Stress heatmap: {heat ? 'on' : 'off'}
          </button>
        )}
        <button type="button" aria-pressed={animOn} onClick={() => setAnimOn(a => !a)}>
          Animations and video: {animOn ? 'on' : 'off'}
        </button>
      </div>

      <p className="hint">
        Click a part to inspect it, double-click to see it on its own. Hover for its name and size. Drag to rotate, scroll to zoom.
        {data?.tilt && ' Click the TV to adjust its angle.'}
      </p>
    </>
  )
}

/** Legend for the stress heatmap: the colour scale, then every part ranked from most to least stressed. */
function HeatLegend({ data }: { data: ModelData }) {
  const ranked = Object.entries(data.stress ?? {})
    .filter(([k]) => k !== '_screws')
    .map(([k, s]) => {
      const key = Object.keys(data.specs).filter(sk => k.startsWith(sk)).sort((a, b) => b.length - a.length)[0]
      const extra = k.startsWith('caster_') ? ` (${k.slice(7)})` : ''
      return { label: (key ? data.specs[key][0] : k.replace(/_/g, ' ')) + extra, s: s as Stress }
    })
    .concat(Object.entries(data.stress?._screws ?? {}).map(([k, s]) => ({ label: `Screw: ${k}`, s })))
    .sort((a, b) => b.s.util - a.s.util)
  return (
    <section className="heat" aria-label="Stress heatmap legend">
      <h2>Stress (estimate)</h2>
      <div className="scale" style={{ background: HEAT_GRADIENT }} />
      <div className="scale-labels"><span>0%</span><span>50%</span><span>100% of safe limit</span></div>
      <ol>
        {ranked.map(r => (
          <li key={r.label} title={r.s.how}>
            <span className="swatch" style={{ background: '#' + heatColor(r.s.util).getHexString() }} />
            <span className="name">{r.label}</span><span className="pct">{Math.round(r.s.util * 100)}%</span>
          </li>
        ))}
      </ol>
      <p className="note">Hand calculation, not a simulation: real loads x 2 for bumps when rolling, against 304 stainless yield (205 MPa) or the caster rating (50 kg). Grey parts carry no real load. Hover a part for its numbers.</p>
    </section>
  )
}
