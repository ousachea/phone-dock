import { Suspense, useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import * as THREE from 'three'
import { Canvas, useThree } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import { HEAT_GRADIENT, heatColor, stressText } from './heat'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { Stand, Backdrop, type HideGroup, FINISHES, type Finish, VIEWS, type CamCmd, type StandCam, ADDONS, HIDE_GROUPS } from './Stand'
import { WOODS, type Wood } from './wood'
import { TiltPanel } from './TiltPanel'
import { InspectPanel } from './InspectPanel'
import { PartsList } from './PartsList'
import { lineup, toViewer } from './hardware'
import { cm, toCm } from './units'
import { Icon } from './Icon'
import { Room, bedView, walkView, SHELF_GAP } from './Room'
import { Walk, WalkPad } from './Walk'
import { Painter, useSharpness } from './Painter'
import { VERSIONS, STYLES, DESK, RACK, BED, DRY, MAKEUP, spotOf, type Spot, LAYOUTS, type Layout, WOODED, verFromHash, type Focus, type Hover, type ModelData, type PartInfo, type PartRow, type Stress } from './types'

/** Metal needs something to reflect, or it renders near-black. Built locally, so no HDR download. */
function RoomEnv({ level }: { level: number }) {
  const { gl, scene } = useThree()
  useEffect(() => {
    const pmrem = new THREE.PMREMGenerator(gl)
    const tex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture
    scene.environment = tex
    return () => { scene.environment = null; tex.dispose(); pmrem.dispose() }
  }, [gl, scene])
  useEffect(() => { scene.environmentIntensity = level }, [scene, level])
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


/** how far (m) a model's middle stands off its wall */
/** stand-in colours for the clothes on the second rack */
const CLOTH2: Record<string, string> = {
  rack_work: '#efe6d6', rack_work_trousers: '#6b4a3a', rack_gym: '#b9695a', rack_gym_dark: '#6f3f52', rack_gym_shorts: '#6f3f52', rack_shirts: '#d9a89a', rack_shirts_blue: '#a9b79a',
  rack_shirts_grey: '#d8c08c', rack_shirts_navy: '#7a5668', rack_trousers: '#c9b79c', rack_trousers_navy: '#5d6b52', rack_trousers_black: '#3a3236',
}
const gapOf = (ver: string) => ver === DESK ? 0.34 : ver === RACK ? 0.29 : ver === BED ? SHELF_GAP : ver === DRY ? 0.28 : ver === MAKEUP ? 0.24 : ver === 'v25' ? 0.125 : 0.5

export default function App() {
  const [ver, setVer] = useState<string>(verFromHash)
  // each style has its own URL (#cabinet); older stainless versions use their id (#v21)
  useEffect(() => {
    const h = '#' + (STYLES[ver] ? STYLES[ver][0].toLowerCase() : ver)
    if (location.hash !== h) history.pushState(null, '', h)
    document.title = ver === DESK ? 'Desk setup · 190 cm desk, two monitors' : ver === RACK ? 'Clothes rack · 110 cm, black steel and walnut' : ver === BED ? 'Headboard shelf · 180 × 20 cm' : ver === DRY ? 'Drying rack · 100 cm, black steel' : ver === MAKEUP ? 'Makeup table · 90 × 42 cm' : `${STYLES[ver]?.[1] ?? `Stainless rolling stand (${ver})`} · 55" rolling TV stand`
  }, [ver])
  useEffect(() => {
    const on = () => setVer(verFromHash())
    addEventListener('popstate', on)
    return () => removeEventListener('popstate', on)
  }, [])
  const spot = spotOf(ver), desk = spot === 'desk', stand = spot === 'stand'
  const lastStand = useRef('v25')   // the stand to come back to from the desk or the rack
  if (stand) lastStand.current = ver
  const [layout, setLayout] = useState<Layout>(() => LAYOUTS.find(([l]) => l === localStorage.getItem('tvstand-layout'))?.[0] ?? '')
  useEffect(() => { localStorage.setItem('tvstand-layout', layout) }, [layout])
  const deskFile = layout ? `${DESK}-${layout}` : DESK, file = desk ? deskFile : ver   // the model to load
  const others = [DESK, lastStand.current, RACK, BED, DRY, MAKEUP].filter(v => spotOf(v) !== spot)   // the ones elsewhere in the room
  const style = STYLES[ver] ? ver : 'v22'   // earlier versions all belong to the stainless style
  const [loaded, setData] = useState<{ file: string; data: ModelData } | null>(null)
  const raw = loaded?.file === file ? loaded.data : null   // never the last model's data with this one's shape
  const [hIdx, setHIdx] = useState(0)
  const [room, setRoom] = useState(true)
  const [hidden, setHidden] = useState<HideGroup[]>([])
  const toggleHide = (g: HideGroup) => setHidden(h => (h.includes(g) ? h.filter(x => x !== g) : [...h, g]))
  useEffect(() => setHidden([]), [spot])   // each place has its own switches
  const [view, setView] = useState<'exploded' | 'list'>('list')
  const hset = raw?.heights?.[hIdx]
  const data = raw   // one model for every TV height: the viewer slides the parts that move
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
  const [cam, setCam] = useState<StandCam | null>(null)
  const [walking, setWalking] = useState(false)
  useEffect(() => setWalking(false), [ver, apart, room])   // each of these moves the camera itself
  const camGo = (cmd: CamCmd, at?: StandCam['at']) => {
    setCam(c => ({ cmd, at, n: (c?.n ?? 0) + 1 }))
    if (cmd !== 'in' && cmd !== 'out') setWalking(cmd === 'walk')
  }
  const lieDown = () => { closeInspect(); camGo('bed', bedView(spot, gapOf(ver))) }
  const [optsOpen, setOptsOpen] = useState(false)
  const [mount, setMount] = useState<'hangers' | 'standard'>('hangers')
  const offMount: HideGroup = mount === 'standard' ? 'mount_hangers' : 'mount_std'
  const stageHidden = useMemo(() => {
    // a cable goes when either of the things it joins does
    const cables: Partial<Record<HideGroup, HideGroup[]>> = {
      acc_screen_cables: ['acc_screens'], acc_laptop_cable: ['acc_laptop'], acc_bar_cable: ['acc_bar'], acc_aux: ['acc_bar', 'acc_screens'], acc_homepod_power: ['acc_homepod'], acc_ps4_hdmi: ['acc_ps4', 'acc_walltv'], acc_walltv_power: ['acc_walltv'], acc_raceway: [], acc_gamepad_usb: layout === 'clean' ? ['acc_gamepad'] : ['acc_gamepad', 'acc_tower'], acc_lan_walltv: ['acc_walltv'], acc_lan_ps4: ['acc_ps4'], acc_straps_arms: ['acc_screens'], acc_straps_laptop: ['acc_laptop'], acc_straps_dell: ['acc_dell'], acc_lightbar_usb: ['acc_lightbar', 'acc_screens'], acc_phones_usb: ['acc_phones'], acc_watch_usb: ['acc_watch', 'acc_tower'], acc_walllight_usb: ['acc_walltv', 'acc_walllight'], acc_walltv_pc: ['acc_walltv', 'acc_tower'], acc_walltv_bar: ['acc_walltv', 'acc_bar'], acc_ps4_power: ['acc_ps4'],
      acc_dell_hdmi: ['acc_dell', 'acc_tower'], acc_dell_power: ['acc_dell'], acc_touch_cables: ['acc_touch', 'acc_phones'], acc_touch_power: ['acc_touch'], acc_tower_power: ['acc_tower'],
      acc_cables: ['acc_gear'], acc_lan_console: ['acc_gear', 'console'], acc_lan_pc: ['acc_gear', 'acc_pc'], acc_lan_tv: ['acc_gear', 'tv'],
      acc_hdmi_console: ['tv', 'console'], acc_hdmi_pc: ['tv', 'acc_pc'], acc_hdmi_soundbar: ['tv', 'acc_shelves'], acc_usb_led: ['tv', 'acc_light'], acc_usb_shelf: ['acc_gear', 'acc_light', 'acc_shelves'],
      acc_power_console: ['acc_gear', 'console'], acc_power_pc: ['acc_gear', 'acc_pc'], acc_power_tv: ['acc_gear', 'tv'], acc_power_soundbar: ['acc_gear', 'acc_shelves'],
      acc_power_charger: ['acc_gear', 'acc_devices', 'acc_shelves'], acc_usb_charge: ['acc_devices', 'acc_shelves'],
    }
    const off = (Object.keys(cables) as HideGroup[]).filter(g => ['acc_cables' as const, ...cables[g]!].some(x => hidden.includes(x)))
    if (hidden.includes('acc_walltv')) off.push('acc_walllight')
    if (hidden.includes('acc_screens')) off.push('acc_lightbar')   // it sits on them
    if (hidden.includes('acc_light') || hidden.includes('acc_shelves')) off.push('acc_glow')   // the shelf lights need both
    if (hidden.includes('acc_shelves')) off.push('acc_devices')   // they sit on the lower one
    return [...new Set<HideGroup>([...hidden, offMount, ...off])]
  }, [hidden, offMount, layout])   // phones: the options fold away behind one button
  const [finish, setFinish] = useState<Finish>('stainless')
  const [woods, setWoods] = useState<Record<Spot, Wood>>({ stand: 'walnut', desk: 'white', rack: 'walnut', bed: 'walnut', dry: 'walnut', makeup: 'walnut' })   // each place keeps its own
  const wood = woods[spot], setWood = (w: Wood) => setWoods(o => ({ ...o, [spot]: w }))
  const [listOpen, setListOpen] = useState(true)
  const tipRef = useRef<HTMLDivElement>(null)
  const [swung, setSwung] = useState(false), [armsHome, setArmsHome] = useState(0)   // a monitor was moved on its arm; put them back
  const [drawerOpen, setDrawerOpen] = useState(false)   // the rack's drawer
  const screws = useMemo(() => (data?.screws ?? []).filter(s => !(mount === 'standard' && s.clamps.some(c => c.startsWith('hanger_')))), [data, mount])
  // the parts that count: not the unused TV mount, nor add-ons switched off
  const shownRows = useMemo(() => {
    const off: string[] = [offMount, ...stageHidden.filter(g => g.startsWith('acc_'))].flatMap(g => HIDE_GROUPS[g as HideGroup])
    return rows.filter(r => !r.names?.every(n => off.includes(n)))
  }, [rows, offMount, stageHidden])
  const addons = ADDONS.filter(([g]) => HIDE_GROUPS[g].some(n => data?.explode?.[n]))

  const closeInspect = useCallback(() => { setSelected(null); setActiveScrew(null); setFocus(null); setIsolated(null) }, [])

  useEffect(() => {
    let live = true
    setData(null); setHIdx(0); setError(null); setTilt(0); setTiltOpen(false); setHover(null); setCam(null); closeInspect()   // a new model starts from its own view
    fetch(`${import.meta.env.BASE_URL}models/${file}.json?v=${import.meta.env.VITE_BUILD}`)
      .then(r => { if (!r.ok) throw new Error(`${r.status} loading ${file}.json`); return r.json() })
      .then((d: ModelData) => { if (live) setData({ file, data: d }) })
      .catch((e: Error) => { if (live) setError(e.message) })
    return () => { live = false }
  }, [file, closeInspect])

  useEffect(() => { localStorage.setItem('tvstand-anim', animOn ? 'on' : 'off') }, [animOn])
  const [night, setNight] = useState(() => localStorage.getItem('tvstand-night') === 'on')
  useEffect(() => { localStorage.setItem('tvstand-night', night ? 'on' : 'off') }, [night])

  // keep the tooltip on screen
  useLayoutEffect(() => {
    const el = tipRef.current
    if (!el || !hover) return
    el.style.left = Math.min(hover.x + 16, innerWidth - el.offsetWidth - 8) + 'px'
    el.style.top = Math.min(hover.y + 16, innerHeight - el.offsetHeight - 8) + 'px'
  }, [hover])

  const sharp = useSharpness()
  const lit = room && !isolated   // in the room: daylight
  const dark = night && lit && !apart && !(heat && !!data?.stress)   // parts laid out and the heatmap keep their even light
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
  const partMesh = (name: string) => { let root: THREE.Object3D | null = selected; while (root?.parent) root = root.parent; return root?.getObjectByName(name) as THREE.Mesh | undefined }
  // a clicked cable stays where it is, framed with everything it joins; any other part is shown on its own
  const inspect = (m: THREE.Mesh) => {
    const ends = apart ? undefined : data?.links?.[m.userData.name as string]
    if (!ends) return isolatePart(m)
    let root: THREE.Object3D = m
    while (root.parent) root = root.parent
    const b = new THREE.Box3().setFromObject(m)
    for (const n of ends) { const o = root.getObjectByName(n); if (o) b.expandByObject(o) }
    setSelected(m); setActiveScrew(null); setIsolated(null); setHover(null)
    setFocus({ center: b.getCenter(new THREE.Vector3()).toArray(), radius: b.getSize(new THREE.Vector3()).length() / 2 })
  }
  const inspectName = (name: string) => { const m = partMesh(name); if (m) inspect(m) }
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

  const ports = hover?.part ? data?.ports?.[hover.part] : undefined
  return (
    <>
      <Canvas camera={{ fov: 35, near: 0.02, far: 50 }} dpr={sharp} onPointerMissed={() => setHover(null)}>
        <color attach="background" args={[dark ? '#0c111d' : room ? '#e6dfd4' : '#eef1f5']} />
        {room && !isolated && <Room spot={spot} gap={apart ? 1.5 : gapOf(ver)} night={dark} animOn={animOn} onBed={lieDown} flat={apart && view === 'list'}
          others={[...others.map(v => {
            const f = v === DESK ? deskFile : v
            return { spot: spotOf(v), gap: gapOf(v), node: <Suspense fallback={null}><Backdrop key={f} ver={v} file={f} finish={finish} wood={woods[spotOf(v)]} /></Suspense> }
          }), { spot: 'rack2' as const, gap: gapOf(RACK), node: <Suspense fallback={null}><Backdrop ver={RACK} file={RACK} finish={finish} wood={woods.rack} cloth={CLOTH2} /></Suspense> }]} />}
        <RoomEnv level={dark ? 0.14 : lit ? 0.42 : 1} />
        <Painter />
        <DebugHook />
        {/* in the room the daylight does most of the work (Room.tsx); a part on its own gets flat, even light */}
        <hemisphereLight args={[dark ? '#a9bdf0' : '#ffffff', '#8a8f99', dark ? 0.16 : lit ? 0.45 : 2.2]} />
        <directionalLight position={[2, 4, 3]} intensity={dark ? 0.1 : lit ? 1.1 : 2.5} />
        <OrbitControls makeDefault enableDamping={animOn} />
        {walking && !focus && !isolated && <Walk spot={spot} gap={gapOf(ver)} />}
        <Suspense fallback={null}>
          {data && (
            <Stand key={file} ver={ver} file={file} data={data} dz={hset?.dz ?? 0} apart={apart} animOn={animOn} tilt={tilt}
              selected={selected} activeScrew={activeScrew} focus={focus} showScrews={showScrews}
              isolated={isolated} room={room} hidden={stageHidden} view={view} onIsolate={inspect} onRemove={g => { closeInspect(); setHidden(h => [...new Set([...h, g])]) }} heat={heat && !!data.stress} finish={finish} wood={wood} cam={cam} mount={mount}
              onHover={setHover} onTvClick={() => setTiltOpen(true)} onScrew={selectScrew}
              onSwing={setSwung} armsHome={armsHome} drawerOpen={drawerOpen} onParts={setRows} />
          )}
        </Suspense>
      </Canvas>

      <header className="bar">
        <div className="field" role="group" aria-label="Room">
          <Icon name="home" />
          <span className="label">Room</span>
          <div className="seg">
            <button type="button" aria-pressed={stand} onClick={() => { if (!stand) setVer(lastStand.current) }}>TV stand</button>
            <button type="button" aria-pressed={desk} onClick={() => { if (!desk) { setApart(false); setVer(DESK) } }}>Desk</button>
            <button type="button" aria-pressed={spot === 'rack'} onClick={() => { if (spot !== 'rack') { setApart(false); setVer(RACK) } }}>Clothes rack</button>
            <button type="button" aria-pressed={spot === 'bed'} onClick={() => { if (spot !== 'bed') { setApart(false); setVer(BED) } }}>Headboard</button>
            <button type="button" aria-pressed={spot === 'dry'} onClick={() => { if (spot !== 'dry') { setApart(false); setVer(DRY) } }}>Laundry</button>
            <button type="button" aria-pressed={spot === 'makeup'} onClick={() => { if (spot !== 'makeup') { setApart(false); setVer(MAKEUP) } }}>Makeup</button>
          </div>
        </div>
        {desk && <div className="field" role="group" aria-label="Desk layout">
          <Icon name="layers" />
          <span className="label">Layout</span>
          <div className="seg">
            {LAYOUTS.map(([l, short, full]) => (
              <button key={l} type="button" aria-pressed={layout === l} title={full} onClick={() => { if (layout !== l) setLayout(l) }}>{short}</button>
            ))}
          </div>
        </div>}
        {stand && <div className="field" role="tablist" aria-label="Stand style">
          <Icon name="box" />
          <span className="label">Style</span>
          <div className="seg">
            {Object.entries(STYLES).filter(([v]) => spotOf(v) === 'stand').map(([v, [short, full]]) => (
              <button key={v} type="button" role="tab" aria-selected={style === v} aria-pressed={style === v} title={full}
                onClick={() => { if (style !== v) setVer(v) }}>{short}</button>
            ))}
          </div>
        </div>}
        {stand && style === 'v22' && (
          <div className="field">
            <Icon name="layers" />
            <label htmlFor="ver">Version</label>
            <select id="ver" value={ver} onChange={e => setVer(e.target.value)}>
              {VERSIONS.filter(v => v === 'v22' || !STYLES[v]).map(v => <option key={v} value={v}>{v}{v === 'v22' ? ' (latest)' : ''}</option>)}
            </select>
          </div>
        )}
        {raw?.heights && (
          <div className="field" role="group" aria-labelledby="height-label">
            <Icon name="height" />
            <span id="height-label" className="label">TV height</span>
            <div className="seg">
              {raw.heights.map((h, i) => (
                <button key={h.file} type="button" aria-pressed={i === hIdx} title={h.label}
                  onClick={() => { if (i !== hIdx) { closeInspect(); setHIdx(i) } }}>
                  {h.label.replace('TV centre ', '')}
                </button>
              ))}
            </div>
          </div>
        )}
        {data?.specs.std_plate && (
          <div className="field" role="group" aria-labelledby="mount-label">
            <Icon name="box" />
            <span id="mount-label" className="label">TV mount</span>
            <div className="seg">
              {([['hangers', 'Hangers', 'The custom stainless hangers'], ['standard', 'Standard', 'A store-bought universal flat wall-mount kit']] as const).map(([k, label, title]) => (
                <button key={k} type="button" aria-pressed={mount === k} title={title}
                  onClick={() => { if (k !== mount) { closeInspect(); setMount(k) } }}>{label}</button>
              ))}
            </div>
          </div>
        )}
        {data && rows.length > 0 && (
          <div className="stats" aria-label="Build totals">
            <span><Icon name="box" /><b>{shownRows.reduce((n, r) => n + (r.extra ? 0 : r.qty), 0)}</b> parts</span>
            {screws.length > 0 && <>
              <span><Icon name="screw" /><b>{screws.length}</b> screws ({(n => `${n} size${n === 1 ? '' : 's'}`)(new Set(screws.map(sc => sc.size)).size)})</span>
              <span><Icon name="wrench" />{data.tools ?? '1 Allen key'}</span>
            </>}
          </div>
        )}
        {!data && !error && <span className="status">Loading…</span>}
        {error && <span className="status error" role="alert">Couldn't load {file}: {error}</span>}
      </header>

      {hover && (
        <div ref={tipRef} className="tip" role="status" aria-live="polite">
          <b>{hover.info.label}</b>{hover.info.spec}
          <div className="size">Size: {cm(hover.info.size.x)} W × {cm(hover.info.size.z)} D × {cm(hover.info.size.y)} H</div>
          {hover.angle !== undefined && <div className="size">Angle: {hover.angle ? `tilted ${Math.abs(hover.angle)}° ${hover.angle > 0 ? 'down' : 'up'}` : 'straight, not tilted (0°)'}</div>}
          {ports && (
            <ul className="ports">
              {ports.map(([port, cable]) => <li key={port}><b>{port}:</b> {cable === '?' ? 'exact model not known' : cable ? `used by ${(data?.links?.[cable] ?? []).filter(n => n !== hover.part).map(n => (n.includes(' ') ? n : partLabel(n)).replace(/ \(.*/, '')).join(', ')}` : <em>free</em>}</li>)}
            </ul>
          )}
          {heat && hover.info.stress && (
            <div className="size"><b>Stress:</b> {stressText(hover.info.stress)}{hover.info.stress.where && hover.info.stress.where !== '-' ? `, at ${hover.info.stress.where}` : ''}. {hover.info.stress.how}</div>
          )}
        </div>
      )}

      {inspecting ? (
        <InspectPanel part={selected?.userData.info as PartInfo ?? null} partName={selected?.userData.name ?? null}
          screws={screws} activeScrew={activeScrew} partLabel={partLabel} isolated={!!isolated} rows={shownRows} drill={data?.drill?.[selected?.userData.name ?? ''] ?? null}
          onScrew={selectScrew} onBack={backToPart} onClose={closeInspect} onShowAll={showAll} onIsolate={() => selected && isolatePart(selected)}
          links={data?.links ?? {}} onPart={inspectName} />
      ) : apart && listOpen && (
        <PartsList rows={shownRows} screws={screws} boltsSpec={data?.specs.bolts ? toCm(data.specs.bolts[1]) : null}
          onScrew={selectScrew} onClose={() => setListOpen(false)} />
      )}

      {tiltOpen && data?.tilt && (
        <TiltPanel range={data.tilt} tilt={tilt} animOn={animOn} onTilt={setTilt} onClose={() => setTiltOpen(false)} />
      )}

      {heat && data?.stress && <HeatLegend data={data} />}

      <div className={`actions${optsOpen ? ' open' : ''}`}>
        <button type="button" className="act opts-toggle" aria-expanded={optsOpen} onClick={() => setOptsOpen(o => !o)}>
          <Icon name="list" /><span>{optsOpen ? 'Hide options' : 'Options'}</span>
        </button>
        {swung && !apart && (
          <button type="button" className="act" onClick={() => setArmsHome(n => n + 1)}>
            <Icon name="together" /><span>Put monitors back</span>
          </button>
        )}
        {apart && !listOpen && view !== 'list' && (
          <button type="button" className="act" onClick={() => setListOpen(true)}>
            <Icon name="list" /><span>Parts list</span>
          </button>
        )}
        {screws.length > 0 && !apart && (
          <button type="button" className="act" aria-pressed={showScrews} onClick={() => setShowScrews(s => !s)}>
            <Icon name="screw" /><span>Screw points</span><span className="pill">{showScrews ? 'On' : 'Off'}</span>
          </button>
        )}
        {data?.stress && (
          <button type="button" className="act" aria-pressed={heat} onClick={() => setHeat(h => !h)}>
            <Icon name="heat" /><span>Stress heatmap</span><span className="pill">{heat ? 'On' : 'Off'}</span>
          </button>
        )}
        {data?.explode?.rack_drawer && !apart && (
          <button type="button" className="act" aria-pressed={drawerOpen} onClick={() => { closeInspect(); setDrawerOpen(o => !o) }}>
            <Icon name="box" /><span>Underwear drawer</span><span className="pill">{drawerOpen ? 'Open' : 'Closed'}</span>
          </button>
        )}
        {addons.length > 0 && (
          <div className="act viewsw hiderow" role="group" aria-label="Add-ons">
            <Icon name="layers" /><span>Add-ons</span>
            <div className="seg">
              {addons.map(([g, label, full]) => (
                <button key={g} type="button" aria-pressed={!hidden.includes(g)} title={`Show or hide ${full}`} onClick={() => { closeInspect(); toggleHide(g) }}>{label}</button>
              ))}
            </div>
          </div>
        )}
        {stand && <div className="act viewsw hiderow" role="group" aria-label="Hide parts">
          <Icon name="eye" /><span>Hide</span>
          <div className="seg">
            {([['tv', 'TV', 'the TV'], ['console', 'Console', 'the console tray'], ['pc', 'PC', 'the PC and its shelf'], ['brackets', 'Brackets', 'the device brackets']] as const).filter(([g]) => g === 'tv' || g === 'console' || rows.some(r => r.names?.some(n => HIDE_GROUPS[g].includes(n)))).map(([g, label, full]) => (
              <button key={g} type="button" aria-pressed={hidden.includes(g)} title={`Hide ${full}`} aria-label={`Hide ${full}`} onClick={() => toggleHide(g)}>{label}</button>
            ))}
          </div>
        </div>}
        <button type="button" className="act" aria-pressed={room} onClick={() => setRoom(r => !r)}>
          <Icon name="home" /><span>Home background</span><span className="pill">{room ? 'On' : 'Off'}</span>
        </button>
        {room && <button type="button" className="act" aria-pressed={night} onClick={() => setNight(n => !n)}>
          <Icon name="moon" /><span>Night time</span><span className="pill">{night ? 'On' : 'Off'}</span>
        </button>}
        <button type="button" className="act" aria-pressed={animOn} onClick={() => setAnimOn(a => !a)}>
          <Icon name="play" /><span>Animations and video</span><span className="pill">{animOn ? 'On' : 'Off'}</span>
        </button>
        <div className="act viewsw" role="group" aria-label="Take-apart view">
          <span>Take-apart view</span>
          <div className="seg">
            <button type="button" aria-pressed={view === 'exploded'} onClick={() => setView('exploded')}>3D</button>
            <button type="button" aria-pressed={view === 'list'} onClick={() => setView('list')}>List</button>
          </div>
        </div>
        <button type="button" className="act primary" aria-pressed={apart} onClick={toggleApart}>
          <Icon name={apart ? 'together' : 'apart'} /><span>{apart ? 'Put together' : 'Take apart'}</span>
        </button>
      </div>

      <div className="camtools" role="toolbar" aria-label="Camera">
        {desk && !apart && <button type="button" title="See the desk from the chair" onClick={() => { closeInspect(); camGo('sit') }}>Sit</button>}
        {room && !apart && spot !== 'bed' && <button type="button" title="See the room from the bed" onClick={lieDown}>Bed</button>}
        {room && !apart && <button type="button" aria-pressed={walking} title="Walk around the room" onClick={() => { closeInspect(); if (walking) camGo('angle'); else camGo('walk', walkView(spot, gapOf(ver))) }}>Walk</button>}
        {(Object.keys(VIEWS) as (keyof typeof VIEWS)[]).map(k => (
          <button key={k} type="button" onClick={() => camGo(k)}>{VIEWS[k].label}</button>
        ))}
        <span className="sep" aria-hidden="true" />
        <button type="button" className="zoom" aria-label="Zoom out" title="Zoom out" onClick={() => camGo('out')}><Icon name="minus" /></button>
        <button type="button" className="zoom" aria-label="Zoom in" title="Zoom in" onClick={() => camGo('in')}><Icon name="plus" /></button>
      </div>
      {!selected && !apart && (
        <div className="finishbar" role="group" aria-label="Frame colour">
          <span>Frame colour</span>
          {(Object.keys(FINISHES) as Finish[]).map(k => (
            <button key={k} type="button" className={`swatch sw-${k}`} aria-pressed={finish === k} title={FINISHES[k].label}
              aria-label={FINISHES[k].label} onClick={() => setFinish(k)} />
          ))}
          <b>{FINISHES[finish].label}</b>
          {WOODED.includes(ver) && <>
            <span>Boards</span>
            {(Object.keys(WOODS) as Wood[]).map(k => (
              <button key={k} type="button" className={`swatch wood-${k}`} aria-pressed={wood === k} title={`${WOODS[k].label} boards`}
                aria-label={`${WOODS[k].label} boards`} onClick={() => setWood(k)} />
            ))}
          </>}
        </div>
      )}
      {walking && !focus && !isolated && <WalkPad />}
      <p className={dark ? 'hint night' : 'hint'}>
        {walking && 'W A S D or the arrow keys walk, drag to look around. '}Click a part{(desk || stand) && ' or cable'} to inspect it.{addons.length > 0 && ' Right-click an add-on to remove it.'} {walking ? '' : data?.arms && !apart ? 'Drag to rotate, or drag a 27" monitor to swing it.' : 'Drag to rotate, scroll to zoom.'}
        {room && !apart && spot !== 'bed' && ' Click the bed to lie down.'}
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
      <p className="note">Hand calculation, not a simulation: real loads x 2 for bumps when rolling, against the material's safe limit or the caster rating. Grey parts carry no real load. Hover a part for its numbers.</p>
    </section>
  )
}
