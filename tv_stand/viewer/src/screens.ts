import * as THREE from 'three'

// What the desk room's screens show, drawn in code. Made-up apps, no real logos.
type G = CanvasRenderingContext2D
const FONT = 'px -apple-system, "Segoe UI", Roboto, sans-serif'
const rand = (seed: number) => () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647 }

function box(g: G, x: number, y: number, w: number, h: number, r: number, fill: string) {
  g.fillStyle = fill; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill()
}
function text(g: G, s: string, x: number, y: number, size: number, fill: string, weight = 400) {
  g.fillStyle = fill; g.font = `${weight} ${size}${FONT}`; g.fillText(s, x, y)
}

/** layered hills under a sky, like a photo wallpaper */
export function hills(g: G, w: number, h: number, sky: string[], land: string[], seed = 7) {
  const s = g.createLinearGradient(0, 0, 0, h * 0.8)
  sky.forEach((c, i) => s.addColorStop(i / (sky.length - 1), c))
  g.fillStyle = s; g.fillRect(0, 0, w, h)
  const glow = g.createRadialGradient(w * 0.68, h * 0.42, 0, w * 0.68, h * 0.42, h * 0.6)
  glow.addColorStop(0, 'rgba(255,240,210,.75)'); glow.addColorStop(1, 'rgba(255,240,210,0)')
  g.fillStyle = glow; g.fillRect(0, 0, w, h)
  const r = rand(seed)
  land.forEach((c, i) => {
    const y0 = h * (0.5 + i * 0.13), a = r() * 9, b = r() * 9, amp = h * (0.13 - i * 0.015)
    g.fillStyle = c; g.beginPath(); g.moveTo(0, h)
    for (let x = 0; x <= w; x += 4) {
      const u = x / w
      g.lineTo(x, y0 + amp * (Math.sin(u * 5 + a) * 0.6 + Math.sin(u * 13 + b) * 0.25 + Math.sin(u * 37 + a) * 0.06))
    }
    g.lineTo(w, h); g.fill()
  })
}

function frame(g: G, x: number, y: number, w: number, h: number, fill: string, bar: string) {
  g.save(); g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = 28; g.shadowOffsetY = 10
  box(g, x, y, w, h, 10, fill); g.restore()
  g.save(); g.beginPath(); g.roundRect(x, y, w, h, 10); g.clip()
  g.fillStyle = bar; g.fillRect(x, y, w, 28); g.restore()
  ;['#ff5f57', '#febc2e', '#28c840'].forEach((c, i) => { g.fillStyle = c; g.beginPath(); g.arc(x + 16 + i * 16, y + 14, 5, 0, 7); g.fill() })
}

function code(g: G, x: number, y: number, w: number, h: number, seed: number) {
  frame(g, x, y, w, h, '#1e2029', '#2b2e3a')
  const side = w > 420 ? 120 : 0, r = rand(seed), colours = ['#c792ea', '#82aaff', '#c3e88d', '#f78c6c', '#a6accd', '#a6accd', '#89ddff']
  if (side) {
    g.fillStyle = '#191b23'; g.fillRect(x, y + 28, side, h - 38)
    for (let i = 0; i * 20 < h - 70; i++) box(g, x + 14 + (i % 4 ? 12 : 0), y + 46 + i * 20, 40 + r() * 46, 6, 3, i === 5 ? '#82aaff' : '#4a4f63')
  }
  let indent = 0
  for (let i = 0; 44 + i * 17 < h - 14; i++) {
    const ly = y + 46 + i * 17
    text(g, String(i + 1), x + side + 10, ly + 6, 10, '#4a4f63')
    if (r() < 0.12) { indent = 0; continue }
    let lx = x + side + 40 + indent * 18
    for (let k = 0, n = 1 + Math.floor(r() * 5); k < n; k++) {
      const len = 16 + r() * 62
      if (lx + len > x + w - 24) break
      box(g, lx, ly, len, 6, 3, colours[Math.floor(r() * colours.length)]); lx += len + 8
    }
    indent = Math.max(0, Math.min(4, indent + Math.floor(r() * 3) - 1))
  }
}

function browser(g: G, x: number, y: number, w: number, h: number) {
  frame(g, x, y, w, h, '#ffffff', '#e4e6ea')
  box(g, x + 80, y + 6, w - 160, 16, 8, '#ffffff')
  text(g, 'Weekend in the mountains', x + 34, y + 76, 24, '#20242c', 700)
  text(g, 'Travel  ·  8 min read', x + 34, y + 98, 12, '#8a909c')
  g.save(); g.beginPath(); g.roundRect(x + 34, y + 114, w - 68, h * 0.42, 8); g.clip()
  g.translate(x + 34, y + 114); hills(g, w - 68, h * 0.42, ['#5b9bd5', '#cfe4f2'], ['#7d9a8c', '#4f7562', '#2f4f3f'], 31); g.restore()
  for (let i = 0; y + 140 + h * 0.42 + i * 18 < y + h - 20; i++) box(g, x + 34, y + 136 + h * 0.42 + i * 18, (w - 68) * (i % 5 === 4 ? 0.55 : 0.93 + (i % 3) * 0.03), 7, 3, '#c9cdd5')
}

function chat(g: G, x: number, y: number, w: number, h: number) {
  frame(g, x, y, w, h, '#f6f7f9', '#e4e6ea')
  const lines: [string, boolean][] = [['Dinner at 7?', false], ['Yes, see you there', true], ['Bring the photos', false], ['On my way', true], ['Great!', false]]
  g.font = `400 13${FONT}`
  lines.forEach(([s, mine], i) => {
    const bw = g.measureText(s).width + 24, by = y + 46 + i * 40
    if (by + 28 > y + h - 40) return
    box(g, mine ? x + w - bw - 14 : x + 14, by, bw, 28, 14, mine ? '#2f7cf6' : '#e2e5ea')
    text(g, s, (mine ? x + w - bw - 14 : x + 14) + 12, by + 19, 13, mine ? '#fff' : '#20242c')
  })
  box(g, x + 14, y + h - 34, w - 28, 22, 11, '#ffffff')
}

function desktopBars(g: G, w: number, h: number) {
  g.fillStyle = 'rgba(20,24,34,.45)'; g.fillRect(0, 0, w, 20)
  text(g, 'File   Edit   View   Window', 14, 14, 11, '#fff'); text(g, 'Sat 10:24', w - 66, 14, 11, '#fff')
  const icons = ['#3b82f6', '#22c55e', '#f59e0b', '#ef4444', '#a855f7', '#14b8a6', '#e5e7eb', '#64748b'], dw = icons.length * 40 + 12
  box(g, (w - dw) / 2, h - 50, dw, 44, 12, 'rgba(255,255,255,.28)')
  icons.forEach((c, i) => {
    const x = (w - dw) / 2 + 10 + i * 40
    box(g, x, h - 44, 32, 32, 8, c); box(g, x + 9, h - 35, 14, 14, i % 2 ? 7 : 3, 'rgba(255,255,255,.85)')
  })
}

function lockScreen(g: G, w: number, h: number, sky: string[], land: string[], seed: number) {
  hills(g, w, h, sky, land, seed)
  g.textAlign = 'center'
  text(g, 'Saturday 27', w / 2, h * 0.13, h * 0.024, '#fff', 600); text(g, '10:24', w / 2, h * 0.225, h * 0.095, '#fff', 700)
  g.textAlign = 'left'
  box(g, w * 0.06, h * 0.7, w * 0.88, h * 0.09, h * 0.022, 'rgba(255,255,255,.72)'); box(g, w * 0.1, h * 0.722, h * 0.046, h * 0.046, h * 0.012, '#22c55e')
  text(g, 'Charging', w * 0.1 + h * 0.06, h * 0.742, h * 0.02, '#20242c', 600); text(g, '86%', w * 0.1 + h * 0.06, h * 0.768, h * 0.018, '#4b5563')
}

function dial(g: G, w: number, h: number, face: string, ink: string) {
  g.fillStyle = face; g.fillRect(0, 0, w, h); g.translate(w / 2, h / 2)
  const r = w / 2, bar = (deg: number, from: number, to: number, t: number, c = ink) => { g.save(); g.rotate(deg * Math.PI / 180); g.fillStyle = c; g.fillRect(-r * t / 2, -r * to, r * t, r * (to - from)); g.restore() }
  for (let i = 0; i < 60; i++) bar(i * 6, i % 5 ? 0.88 : 0.72, 0.93, i % 5 ? 0.012 : 0.045)
  bar(312, -0.1, 0.48, 0.06); bar(144, -0.1, 0.74, 0.04); bar(200, -0.18, 0.8, 0.014, '#c8553d')
}

const KEYS: [label: string, width?: number][][] = [
  ['esc', 'F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F7', 'F8', 'F9', 'F10', 'F11', 'F12', 'ins', 'prt', 'del'].map(k => [k]),
  [...'`1234567890-='].map(k => [k] as [string]).concat([['backspace', 2], ['home']] as never),
  [['tab', 1.5], ...[...'QWERTYUIOP[]'].map(k => [k] as [string]), ['\\', 1.5], ['pgup']],
  [['caps', 1.75], ...[..."ASDFGHJKL;'"].map(k => [k] as [string]), ['enter', 2.25], ['pgdn']],
  [['shift', 2.25], ...[...'ZXCVBNM,./'].map(k => [k] as [string]), ['shift', 1.75], ['↑'], ['end']],
  [['ctrl', 1.25], ['opt', 1.25], ['cmd', 1.25], ['', 6.25], ['cmd'], ['fn'], ['ctrl'], ['←'], ['↓'], ['→']],
]

const DRAW: Record<string, (g: G, w: number, h: number) => void> = {
  monitor_l_screen: (g, w, h) => { hills(g, w, h, ['#1c2350', '#7a5a9a', '#f0a58a'], ['#5a4a7c', '#3a3360', '#1d1c3a']); code(g, 34, 40, w * 0.6, h - 110, 11); code(g, w * 0.66, 70, w * 0.31, h * 0.6, 23); desktopBars(g, w, h) },
  monitor_r_screen: (g, w, h) => { hills(g, w, h, ['#2f6fb0', '#a9d0ea'], ['#8fb0b5', '#4d7f86', '#22505a'], 19); browser(g, 40, 40, w * 0.56, h - 110); chat(g, w * 0.65, 80, w * 0.3, h * 0.62); desktopBars(g, w, h) },
  desk_laptop_screen: (g, w, h) => { hills(g, w, h, ['#f7b267', '#f4845f', '#7b3e6d'].reverse(), ['#6a3a5e', '#472a4c', '#251a33'], 43); chat(g, w * 0.56, 70, w * 0.38, h * 0.62); desktopBars(g, w, h) },
  desk_dell_screen: (g, w, h) => { hills(g, w, h, ['#20303c', '#6f98a8'], ['#4a6b74', '#2c4850', '#152a30'], 5); code(g, 18, 34, w - 36, h * 0.54, 77); browser(g, 18, h * 0.6, w - 36, h * 0.34) },
  desk_touch_screen: (g, w, h) => {
    const bg = g.createLinearGradient(0, 0, w, h); bg.addColorStop(0, '#1d2433'); bg.addColorStop(1, '#0e1119'); g.fillStyle = bg; g.fillRect(0, 0, w, h)
    text(g, '10:24', 40, 78, 52, '#fff', 600); text(g, 'Saturday, 21°', 42, 106, 17, '#a7b0c2')
    const tiles: [string, string, string][] = [['Lights', '4 on', '#f5b83d'], ['Music', 'Playing', '#ec5f8a'], ['Climate', '21°', '#4aa8ff'], ['Camera', 'Clear', '#56c596'], ['Doors', 'Locked', '#9d7bff'], ['Blinds', '60%', '#ff8a5c'], ['Timer', 'Off', '#6b7488'], ['Scenes', 'Work', '#2fc6c0']]
    const tw = (w - 80 - 48) / 4, th = (h - 140 - 40 - 16) / 2
    tiles.forEach(([n, v, c], i) => {
      const x = 40 + (i % 4) * (tw + 16), y = 134 + Math.floor(i / 4) * (th + 16)
      box(g, x, y, tw, th, 18, '#2a3244'); g.fillStyle = c; g.beginPath(); g.arc(x + 34, y + 36, 17, 0, 7); g.fill()
      text(g, n, x + 18, y + th - 38, 19, '#fff', 600); text(g, v, x + 18, y + th - 16, 15, '#a7b0c2')
    })
  },
  desk_keyboard_keys: (g, w, h) => {
    g.fillStyle = '#cfcdc8'; g.fillRect(0, 0, w, h)
    const u = 19.05 * w / 303.2   // one key; the keys span 303.2 mm
    KEYS.forEach((row, r) => {
      let x = 0
      for (const [k, n = 1] of row) { text(g, k, x + u * 0.2, r * u + u * 0.42, k.length > 1 ? u * 0.21 : u * 0.34, '#15171b', 600); x += n * u }
    })
  },
  desk_iphone_screen: (g, w, h) => { lockScreen(g, w, h, ['#1b2a5a', '#7f6fb5', '#f2b8a0'], ['#54508a', '#34356a', '#181b3c'], 61); box(g, w * 0.36, h * 0.018, w * 0.28, h * 0.024, h * 0.012, '#000') },
  desk_note10_screen: (g, w, h) => { lockScreen(g, w, h, ['#0f4c5c', '#5fa8a8', '#f3d9b1'], ['#3f7f86', '#245a63', '#0f343c'], 97); g.fillStyle = '#000'; g.beginPath(); g.arc(w / 2, h * 0.022, h * 0.011, 0, 7); g.fill() },
  desk_watch_screen: (g, w, h) => {
    g.fillStyle = '#05070b'; g.fillRect(0, 0, w, h); g.translate(w / 2, h / 2)
    const r = w / 2
    for (let i = 0; i < 60; i++) { g.save(); g.rotate(i * Math.PI / 30); g.fillStyle = i % 5 ? '#5b6474' : '#f2f4f8'; g.fillRect(-r * 0.012, -r * 0.94, r * (i % 5 ? 0.014 : 0.03), r * (i % 5 ? 0.06 : 0.15)); g.restore() }
    g.lineWidth = r * 0.05; g.lineCap = 'round'
    ;[['#ff5a5f', 0.7], ['#39d98a', 0.55], ['#3fa9ff', 0.85]].forEach(([c, k], i) => { g.strokeStyle = c as string; g.beginPath(); g.arc(0, r * 0.38, r * (0.24 - i * 0.07), -Math.PI / 2, -Math.PI / 2 + (k as number) * 6.28); g.stroke() })
    ;[[312, 0.46, 0.055, '#fff'], [144, 0.7, 0.04, '#fff'], [200, 0.78, 0.015, '#ff8a3c']].forEach(([a, l, t, c]) => { g.save(); g.rotate((a as number) * Math.PI / 180); g.fillStyle = c as string; g.fillRect(-r * (t as number) / 2, -r * (l as number), r * (t as number), r * (l as number) * 1.12); g.restore() })
  },
  desk_watch_2_dial: (g, w, h) => dial(g, w, h, '#d9d7d0', '#23262c'),
  desk_watch_3_dial: (g, w, h) => dial(g, w, h, '#1b3358', '#d8dde6'),
  desk_tv_screen: (g, w, h) => {
    hills(g, w, h, ['#0f2747', '#3f6f9f', '#f3c693'], ['#5f7f94', '#34566b', '#173443', '#0a1c26'], 13)
    const shade = g.createLinearGradient(0, h * 0.45, 0, h); shade.addColorStop(0, 'rgba(6,10,16,0)'); shade.addColorStop(1, 'rgba(6,10,16,.95)'); g.fillStyle = shade; g.fillRect(0, 0, w, h)
    text(g, 'Home     Films     Series     Games', 44, 44, 16, '#fff', 600)
    text(g, 'The Quiet Valley', 44, h * 0.46, 44, '#fff', 700); text(g, 'Nature  ·  4K', 46, h * 0.46 + 28, 16, '#d5dbe5')
    box(g, 44, h * 0.46 + 46, 104, 36, 18, '#fff'); text(g, 'Play', 80, h * 0.46 + 70, 17, '#10151d', 600)
    const cw = (w - 88 - 64) / 5, skies = [['#ff9966', '#5b2a6e'], ['#2b5876', '#a8d5e5'], ['#134e4a', '#a7e3c0'], ['#41295a', '#e58ab0'], ['#1f2937', '#94a3b8']]
    skies.forEach((s, i) => {
      g.save(); g.beginPath(); g.roundRect(44 + i * (cw + 16), h * 0.73, cw, h * 0.21, 10); g.clip()
      g.translate(44 + i * (cw + 16), h * 0.73); hills(g, cw, h * 0.21, s, ['rgba(20,24,40,.45)', 'rgba(12,16,28,.75)'], 50 + i * 9); g.restore()
    })
  },
}

/** Light up a screen: lay its picture flat over the face that looks at the chair (the models carry no UVs). */
export function addScreen(m: THREE.Mesh) {
  const draw = DRAW[m.userData.name as string]
  if (!draw) return
  const geo = m.geometry.clone(), pos = geo.attributes.position, idx = geo.index
  const p = Array.from({ length: pos.count }, (_, i) => new THREE.Vector3().fromBufferAttribute(pos, i).applyMatrix4(m.matrixWorld))
  const tri = new THREE.Triangle(), n = new THREE.Vector3(), t = new THREE.Vector3()
  let most = 0
  for (let i = 0; i < (idx?.count ?? pos.count); i += 3) {
    const [a, b, c] = [0, 1, 2].map(k => p[idx ? idx.getX(i + k) : i + k])
    tri.set(a, b, c)
    if (tri.getArea() > most * 1.01) { most = tri.getArea(); tri.getNormal(n) }
  }
  if (n.z + n.y < 0) n.negate()
  t.set(0, 1, 0).cross(n)
  if (t.length() < 1e-3) t.set(1, 0, 0)   // lying flat: read from the chair
  const u = t.normalize().clone(), v = n.clone().cross(u)
  const us = p.map(q => q.dot(u)), vs = p.map(q => q.dot(v)), u0 = Math.min(...us), v0 = Math.min(...vs), W = Math.max(...us) - u0, H = Math.max(...vs) - v0
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(p.flatMap((_, i) => [(us[i] - u0) / W, (vs[i] - v0) / H]), 2))
  m.geometry = geo
  const px = 2, w = W > H ? 1000 : 1000 * W / H, h = w * H / W   // drawn on a 1000-wide page at twice the pixels
  const c = document.createElement('canvas')
  c.width = w * px; c.height = h * px
  const g = c.getContext('2d')!
  g.scale(px, px); draw(g, w, h)
  const tex = new THREE.CanvasTexture(c)
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8
  const mat = m.material as THREE.MeshStandardMaterial
  if (m.userData.name === 'desk_keyboard_keys') { mat.color.set(0xffffff); mat.map = tex; return }   // printed, not lit
  mat.color.set(0x000000); mat.emissive.set(0xffffff); mat.emissiveMap = tex; mat.emissiveIntensity = 0.95; mat.roughness = 0.9; mat.metalness = 0; mat.envMapIntensity = 0.25   // matte, or the lamps wash the picture out
  mat.polygonOffset = true; mat.polygonOffsetFactor = -1; mat.polygonOffsetUnits = -8   // it sits under 1 mm off the bezel: no flicker from afar
}
