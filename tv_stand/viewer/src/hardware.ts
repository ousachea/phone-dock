import type { Screw, Vec3 } from './types'

/** model mm (x across, y front-, z up) -> viewer metres (Y up, Z toward the viewer) */
export const toViewer = (p: Vec3): [number, number, number] => [p[0] / 1000, p[2] / 1000, -p[1] / 1000]

export const screwLength = (size: string) => Number(size.split('×')[1]) || 16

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
  }
}
