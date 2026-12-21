import type { Screw, Vec3 } from './types'

/** model mm (x across, y front-, z up) -> viewer metres (Y up, Z toward the viewer) */
export const toViewer = (p: Vec3): [number, number, number] => [p[0] / 1000, p[2] / 1000, -p[1] / 1000]

export const screwLength = (size: string) => Number(size.split('×')[1]) || 16
/** thread diameter in mm (M6 → 6); M8 when the size doesn't say */
export const screwDia = (size: string) => Number(/M(\d+)/.exec(size)?.[1]) || 8
/** socket cap head (ISO 4762): diameter, height, and the Allen key that turns it, in mm */
export const capHead = (size: string) => ({ 5: { d: 8.5, h: 5, key: 4 }, 6: { d: 10, h: 6, key: 5 }, 8: { d: 13, h: 8, key: 6 }, 10: { d: 16, h: 10, key: 8 } } as const)[screwDia(size) as 5 | 6 | 8 | 10] ?? { d: 13, h: 8, key: 6 }

/** screws grouped by size, longest first */
export function bySize(screws: Screw[]) {
  const groups = new Map<string, number[]>()
  screws.forEach((s, i) => groups.set(s.size, [...(groups.get(s.size) ?? []), i]))
  return [...groups.entries()].sort((a, b) => screwLength(b[0]) - screwLength(a[0]))
}

/** where each screw sits in the "taken apart" lineup: a row low down in front of the stand, grouped by
 *  size, clear of the parts that move forward. Labels alternate height so they don't overlap. */
export function lineup(screws: Screw[]) {
  const pos: [number, number, number][] = new Array(screws.length)
  const labels: { text: string; at: [number, number, number] }[] = []
  const groups = bySize(screws)
  const pitch = 0.045, gap = 0.22, z = 0.95, base = 0.1
  const width = groups.reduce((w, [, ids]) => w + ids.length * pitch, 0) + gap * (groups.length - 1)
  let x = -width / 2
  groups.forEach(([size, ids], g) => {
    const half = screwLength(size) / 2000
    labels.push({ text: `${ids.length} × ${size} socket cap`, at: [x + (ids.length * pitch) / 2, base + 2 * half + 0.05 + (g % 2) * 0.06, z] })
    ids.forEach((id, k) => { pos[id] = [x + pitch * (k + 0.5), base + half, z] })
    x += ids.length * pitch + gap
  })
  return { pos, labels }
}

/** nuts the screws thread into, all fitted at the factory */
export function nutCounts(screws: Screw[]) {
  return {
    clinch: screws.filter(s => s.into.includes('clinch nut')).length,
    rivet: screws.filter(s => s.into.includes('rivet nut')).length,
    /** thread size of the rivet nuts, e.g. M6 */
    rivetSize: `M${screwDia(screws.find(s => s.into.includes('rivet nut'))?.size ?? 'M8')}`,
  }
}
