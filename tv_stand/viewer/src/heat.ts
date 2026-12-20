import * as THREE from 'three'
import type { Stress } from './types'

/** Low -> high share of the safe limit: blue, yellow, red (clamped at 100%). */
const HEX = ['#2f6db5', '#26a69a', '#f2c94c', '#f08a24', '#d7301f']   // blue, teal, yellow, orange, red
const STOPS = HEX.map(h => new THREE.Color(h))
export function heatColor(util: number) {
  const u = Math.min(1, Math.max(0, util)) * (STOPS.length - 1), i = Math.min(STOPS.length - 2, Math.floor(u))
  return STOPS[i].clone().lerp(STOPS[i + 1], u - i)
}
export const HEAT_GRADIENT = `linear-gradient(90deg, ${HEX.join(', ')})`

/** "68 MPa of a 205 MPa limit (33%)" */
export const stressText = (s: Stress) =>
  `${s.value} ${s.unit} of a ${s.limit} ${s.unit} limit (${Math.round(s.util * 100)}%)`

/** The stress entry for a part name (longest matching key) or a screw name (its kind). */
export function stressFor(stress: Record<string, Stress> | null | undefined, name: string) {
  if (!stress) return undefined
  const k = Object.keys(stress).filter(k => k !== '_screws' && name.startsWith(k)).sort((a, b) => b.length - a.length)[0]
  return k ? stress[k] : undefined
}
export function screwStress(stress: { _screws?: Record<string, Stress> } | null | undefined, screwName: string) {
  const s = stress?._screws
  if (!s) return undefined
  const n = screwName.toLowerCase()
  const k = Object.keys(s).find(k => n.includes(k))
  return k ? s[k] : undefined
}

console.assert(heatColor(0).getHexString() === '2f6db5' && heatColor(2).getHexString() === 'd7301f', 'heat scale ends')
