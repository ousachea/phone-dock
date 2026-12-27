import * as THREE from 'three'

// Wood veneer drawn in code. The texture covers W x H metres with the grain along u.
const W = 1.2, H = 0.6, PX = 1024

export const hash = (x: number, y: number) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s) }
const smooth = (t: number) => t * t * (3 - 2 * t)
/** value noise, 0..1 */
export function noise(x: number, y: number) {
  const i = Math.floor(x), j = Math.floor(y), u = smooth(x - i), v = smooth(y - j)
  return (hash(i, j) * (1 - u) + hash(i + 1, j) * u) * (1 - v) + (hash(i, j + 1) * (1 - u) + hash(i + 1, j + 1) * u) * v
}

/** board finishes: veneers have a dark and a light grain colour, painted ones a plain colour */
export const WOODS = {
  walnut: { label: 'Walnut', dark: [40, 25, 17], light: [104, 70, 47] },
  oak: { label: 'Oak', dark: [146, 106, 66], light: [214, 178, 132] },
  black: { label: 'Black', color: '#242528' },
  white: { label: 'White', color: '#ecebe7' },
} as const
export type Wood = keyof typeof WOODS

const cache = new Map<Wood, THREE.CanvasTexture>()
export function veneer(wood: 'walnut' | 'oak') {
  const made = cache.get(wood)
  if (made) return made
  const c = document.createElement('canvas')
  c.width = c.height = PX
  const g = c.getContext('2d')!
  const img = g.createImageData(PX, PX)
  const { dark, light } = WOODS[wood]
  for (let y = 0; y < PX; y++) for (let x = 0; x < PX; x++) {
    const u = x / PX * W, v = y / PX * H
    // growth rings: contours of a field stretched along the grain, which makes the long arches of flat-sawn veneer
    const ring = (v * 16 + noise(u * 1.3, v * 6) * 5 + noise(u * 5, v * 30) * 0.5) % 1
    const line = ring < 0.8 ? smooth(ring / 0.8) : smooth((1 - ring) / 0.2)   // slow darkening, sharp edge
    const tone = noise(u * 1.2 + 9, v * 9 + 4)                                // broad colour bands
    const fibre = noise(u * 25, v * 900)
    const pore = noise(u * 60 + 5, v * 1100 + 3) > 0.83 ? 0.16 : 0
    const t = Math.min(1, Math.max(0, 0.68 - line * 0.24 + (tone - 0.5) * 0.5 + (fibre - 0.5) * 0.24 - pore))
    const i = (y * PX + x) * 4
    for (let k = 0; k < 3; k++) img.data[i + k] = dark[k] + (light[k] - dark[k]) * t
    img.data[i + 3] = 255
  }
  g.putImageData(img, 0, 0)
  const tex = new THREE.CanvasTexture(c)
  cache.set(wood, tex)
  tex.colorSpace = THREE.SRGBColorSpace
  tex.wrapS = tex.wrapT = THREE.MirroredRepeatWrapping   // book-matched, so no seam
  tex.anisotropy = 8
  return tex
}

/** The models carry no UVs, so map each face flat, u along the part's longer side; the texture covers w x h metres. */
function mapFlat(m: THREE.Mesh, w: number, h: number) {
  const geo = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone()   // the loaded geometry is shared
  geo.computeBoundingBox()
  const size = geo.boundingBox!.getSize(new THREE.Vector3()).toArray()
  const pos = geo.attributes.position, uv = new Float32Array(pos.count * 2)
  const tri = new THREE.Triangle(), n = new THREE.Vector3()
  for (let i = 0; i < pos.count; i += 3) {
    tri.setFromAttributeAndIndices(pos, i, i + 1, i + 2).getNormal(n)
    const a = n.toArray().map(Math.abs), axis = a.indexOf(Math.max(...a))
    const [along, across] = [0, 1, 2].filter(k => k !== axis).sort((p, q) => size[q] - size[p])
    for (let j = i; j < i + 3; j++) {
      uv[j * 2] = (pos.getComponent(j, along) + axis * 0.37) / w + 0.5   // shifted per axis, so faces differ
      uv[j * 2 + 1] = (pos.getComponent(j, across) + axis * 0.23) / h
    }
  }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2))
  m.geometry = geo
}

/** Give a part wood grain. */
export function addWood(m: THREE.Mesh) {
  mapFlat(m, W, H)
  setWood(m.material as THREE.MeshStandardMaterial, 'walnut')
}

/** materials that get a weave, and the size of 32 threads, metres */
export const WOVEN: Record<string, number> = { speaker_cloth: 0.03, chair_fabric: 0.04, pad_grey: 0.02, homepod_grey: 0.04, pc_mesh: 0.05, speaker_grille: 0.032 }
let weave: THREE.CanvasTexture | null = null, holes: THREE.CanvasTexture | null = null
/** perforated metal: rows of round holes, every other row shifted half a step */
function perforated() {
  const c = document.createElement('canvas')
  c.width = c.height = 256
  const g = c.getContext('2d')!
  g.fillStyle = '#d8d8d8'; g.fillRect(0, 0, 256, 256)
  g.fillStyle = '#1c1c1c'
  for (let y = 0; y < 16; y++) for (let x = 0; x <= 16; x++) { g.beginPath(); g.arc((x + (y % 2) / 2) * 16, y * 16 + 8, 5.2, 0, 7); g.fill() }
  const t = new THREE.CanvasTexture(c)
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8
  return t
}
export function addWeave(m: THREE.Mesh) {
  const mat = m.material as THREE.MeshStandardMaterial, size = WOVEN[mat.name]
  if (!weave) {
    const c = document.createElement('canvas')
    c.width = c.height = 256
    const g = c.getContext('2d')!
    for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) {   // over-under threads, each a little different
      const k = 165 + ((x + y) % 2) * 45 + hash(x, y) * 45
      g.fillStyle = `rgb(${k},${k},${k})`; g.fillRect(x * 8, y * 8, 8, 8)
      g.fillStyle = 'rgba(0,0,0,.28)'; g.fillRect(x * 8, y * 8, (x + y) % 2 ? 8 : 1.5, (x + y) % 2 ? 1.5 : 8)
    }
    weave = new THREE.CanvasTexture(c)
    weave.colorSpace = THREE.SRGBColorSpace; weave.wrapS = weave.wrapT = THREE.RepeatWrapping; weave.anisotropy = 8
  }
  mapFlat(m, size, size)
  mat.map = mat.name === 'speaker_grille' ? holes ??= perforated() : weave; mat.color.multiplyScalar(1.5)   // the weave darkens it
}

/** Show a board (already mapped by addWood) in one of the finishes. */
export function setWood(mat: THREE.MeshStandardMaterial, wood: Wood) {
  const w = WOODS[wood], map = 'color' in w ? null : veneer(wood as 'walnut' | 'oak')
  if (mat.map !== map) { mat.map = map; mat.needsUpdate = true }
  mat.color.set('color' in w ? w.color : 0xffffff)
  mat.metalness = 0; mat.roughness = 0.55
}
