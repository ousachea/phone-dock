import * as THREE from 'three'
import type { ArmData } from './types'

// The spring arms of the desk's 27" monitors: a fixed post, a lower link, an upper link and the screen, each turning about an
// upright axis. Everything is worked out in plan (x, z): give the head a new spot and the elbow follows.
type V = THREE.Vector2
const WALL = -0.335, ELBOW_WALL = -0.31, SEAT = new THREE.Vector2(0, 0.65)   // the wall behind the desk; where you sit
const STEP = 0.008                                      // the screen is moved in steps this long, so it can't jump through anything
const v2 = (p: number[]) => new THREE.Vector2(p[0] / 1000, -p[1] / 1000)
const turn = (p: V, a: number) => { const c = Math.cos(a), s = Math.sin(a); return new THREE.Vector2(p.x * c - p.y * s, p.x * s + p.y * c) }
const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a))
const smooth = THREE.MathUtils.smoothstep

interface Pose { head: V; elbow: V; low: number; high: number; yaw: number }   // turns, radians, from how the model came
interface Soft { m: THREE.Mesh; pos: Float32Array; nor: Float32Array; s: Float32Array }
/** the way back to where the monitors belong: play(0..1) */
export interface Glide { secs: number; play: (t: number) => void }
export interface Arm {
  monitor: string; arm: string
  /** take the screen towards this offset from where it was grabbed */
  drag: (from: V, dx: number, dz: number) => void
  head: () => V
  /** after a move: cables are picked by a fatter copy, which has to follow */
  settle: () => void
  light: () => { x: number; z: number } | null
}

/** the smallest rectangle, seen from above, round the part of a mesh that is higher than minY */
function footprint(m: THREE.Mesh, minY: number): V[] {
  const p = m.geometry.attributes.position, pts: V[] = []
  for (let i = 0; i < p.count; i++) if (p.getY(i) >= minY) pts.push(new THREE.Vector2(p.getX(i), p.getZ(i)))
  let best: V[] = [], area = Infinity
  for (let d = 0; d < 90 && pts.length; d += 2.5) {
    const a = d * Math.PI / 180, b = new THREE.Box2().setFromPoints(pts.map(q => turn(q, -a))), s = b.getSize(new THREE.Vector2())
    if (s.x * s.y < area) { area = s.x * s.y; best = [[b.min.x, b.min.y], [b.max.x, b.min.y], [b.max.x, b.max.y], [b.min.x, b.max.y]].map(([x, y]) => turn(new THREE.Vector2(x, y), a)) }
  }
  return best
}
/** how deep two rectangles are in each other; 0 or less: apart */
function overlap(a: V[], b: V[]) {
  let depth = Infinity
  for (const q of [a, b]) for (let i = 0; i < 2; i++) {
    const n = q[i + 1].clone().sub(q[i]).normalize(), pa = a.map(p => p.dot(n)), pb = b.map(p => p.dot(n))
    depth = Math.min(depth, Math.min(Math.max(...pa), Math.max(...pb)) - Math.max(Math.min(...pa), Math.min(...pb)))
  }
  return depth
}
/** a link of the arm from above: a bar of the given half width */
function bar(a: V, b: V, r: number): V[] {
  const u = b.clone().sub(a).normalize().multiplyScalar(r), n = new THREE.Vector2(-u.y, u.x)
  return [a.clone().sub(u).sub(n), b.clone().add(u).sub(n), b.clone().add(u).add(n), a.clone().sub(u).add(n)]
}
function toSegment(p: THREE.Vector3, a: THREE.Vector3, b: THREE.Vector3) {
  const d = b.clone().sub(a), t = p.clone().sub(a).dot(d) / d.lengthSq()
  return { t, dist: p.distanceTo(a.clone().addScaledVector(d, Math.min(1, Math.max(0, t)))) }
}

export function makeArms(root: THREE.Object3D, data: Record<string, ArmData> | null | undefined): { arms: Arm[]; home: () => Glide | null } {
  const get = (n: string) => root.getObjectByName(n) as THREE.Mesh | undefined
  const fixed = ['desk_dell', 'desk_laptop'].flatMap(n => { const m = get(n); return m ? [footprint(m, 0.83)] : [] })
  const all = Object.entries(data ?? {}).flatMap(([monitor, d]) => {
    const screen = get(monitor), base = get(d.arm)
    if (!screen || !base) return []
    const P = v2(d.post), E = v2(d.elbow), H = v2(d.head), foot = footprint(screen, 0)
    const L1 = P.distanceTo(E), L2 = E.distanceTo(H), side = Math.sign(H.clone().sub(P).cross(E.clone().sub(P)))
    const rest: Pose = { head: H, elbow: E, low: 0, high: 0, yaw: 0 }
    const [z0, z1, z2, z3] = d.z.map(z => z / 1000), at = (p: V, y: number) => new THREE.Vector3(p.x, y, p.y)
    const low = [at(P, z0), at(E, z1)] as const, high = [at(E, z2), at(H, z3)] as const
    const mid = foot.reduce((a, b) => a.add(b), new THREE.Vector2()).divideScalar(4), along = foot[1].clone().sub(foot[0]), across = foot[3].clone().sub(foot[0])

    // how far along the arm a bit of cable belongs: 0 post, 1 lower link, 2 upper link, 3 screen; in between at the joints
    const place = (p: THREE.Vector3, strap: boolean) => {
      const a = toSegment(p, ...low), b = toSegment(p, ...high)
      if (strap) return a.dist < b.dist ? 1 : 2
      const q = new THREE.Vector2(p.x, p.z).sub(mid)
      const gap = Math.hypot(...[along, across].map(e => Math.max(0, Math.abs(q.dot(e)) / e.length() - e.length() / 2)))   // from the screen
      const onHigh = smooth(a.dist / (a.dist + b.dist), 0.35, 0.65), onScreen = smooth(b.dist / (b.dist + gap), 0.35, 0.65) * smooth(b.t, 0.6, 0.95)
      return smooth(p.y, 0.8, 0.86) * (1 + onHigh * (1 + onScreen))
    }
    const soft: Soft[] = [...d.cables, 'desk_straps_arms'].flatMap(n => {
      const m = get(n)
      if (!m) return []
      if (!m.userData.own) { m.geometry = m.geometry.clone(); m.userData.own = true; m.frustumCulled = false }   // the loaded one is shared
      const pos = (m.geometry.attributes.position.array as Float32Array).slice(), nor = (m.geometry.attributes.normal.array as Float32Array).slice()
      const s = new Float32Array(pos.length / 3), p = new THREE.Vector3(), strap = n === 'desk_straps_arms'
      for (let i = 0; i < s.length; i++) { p.fromArray(pos, i * 3); s[i] = strap && Math.sign(p.x - 0.1 * Math.sign(P.x)) !== Math.sign(P.x) ? -1 : place(p, strap) }   // -1: the other arm's strap
      return [{ m, pos, nor, s }]
    })

    let now = rest
    const solve = (h: V): Pose => {
      const u = h.clone().sub(P), n = Math.min(L1 + L2 - 0.004, Math.max(Math.abs(L1 - L2) + 0.004, u.length()))
      u.normalize()
      const a = (L1 * L1 - L2 * L2 + n * n) / (2 * n), k = side * Math.sqrt(Math.max(0, L1 * L1 - a * a))
      const head = P.clone().addScaledVector(u, n), elbow = new THREE.Vector2(P.x + u.x * a - u.y * k, P.y + u.y * a + u.x * k)
      const near = (was: number, to: number) => was + wrap(to - was)       // keep counting past half a turn
      const ang = (a: V, b: V) => Math.atan2(b.y - a.y, b.x - a.x)
      return { head, elbow, low: near(now.low, ang(P, elbow) - ang(P, E)), high: near(now.high, ang(elbow, head) - ang(E, H)),
        yaw: wrap(ang(SEAT, head) - ang(SEAT, H)) }                         // the screen keeps facing the chair
    }
    const shape = (q: Pose) => ({ screen: foot.map(c => turn(c.clone().sub(H), q.yaw).add(q.head)),
      low: bar(P, q.elbow, 0.022), high: bar(q.elbow, q.head, 0.022) })
    const apply = () => {
      const q = now
      const rigid = (m: THREE.Mesh | undefined, from: V, to: V, a: number) => {
        if (!m) return
        const o = turn(from, a)
        m.position.x = to.x - o.x; m.position.z = to.y - o.y; m.quaternion.setFromAxisAngle(THREE.Object3D.DEFAULT_UP, -a)
      }
      rigid(get(d.arm + '_low'), P, P, q.low); rigid(get(d.arm + '_high'), E, q.elbow, q.high)
      for (const n of [d.arm + '_head', monitor, ...d.rides]) rigid(get(n), H, q.head, q.yaw)
      for (const { m, pos, nor, s } of soft) {
        const out = m.geometry.attributes.position, on = m.geometry.attributes.normal
        for (let i = 0; i < s.length; i++) {
          const k = s[i]
          if (k < 0) continue
          // between two parts of the arm it turns part of the way about their joint, so it bends round it
          const [from, to, a] = k <= 1 ? [P, P, q.low * k] : k <= 2 ? [E, q.elbow, q.low + (q.high - q.low) * (k - 1)] : [H, q.head, q.high + (q.yaw - q.high) * (k - 2)]
          const c = Math.cos(a), t = Math.sin(a), x = pos[i * 3] - from.x, z = pos[i * 3 + 2] - from.y, nx = nor[i * 3], nz = nor[i * 3 + 2]
          out.setXYZ(i, to.x + x * c - z * t, pos[i * 3 + 1], to.y + x * t + z * c)
          on.setXYZ(i, nx * c - nz * t, nor[i * 3 + 1], nx * t + nz * c)
        }
        out.needsUpdate = on.needsUpdate = true
      }
    }
    return [{ monitor, d, H, P, E, solve, shape, apply, soft, get now() { return now }, set now(q: Pose) { now = q }, rest }]
  })

  /** how deep the worst clash is with this arm in this pose */
  const clashOf = (me: typeof all[number], q: Pose) => {
    const s = me.shape(q)
    let worst = Math.max(0, ...s.screen.map(c => WALL - c.y), ELBOW_WALL - q.elbow.y, overlap(s.screen, s.low), ...fixed.map(f => overlap(s.screen, f)))
    for (const o of all) if (o !== me) { const t = o.shape(o.now); worst = Math.max(worst, overlap(s.screen, t.screen), overlap(s.screen, t.low), overlap(s.screen, t.high), overlap(s.low, t.screen), overlap(s.high, t.screen)) }
    return worst
  }
  const settle = (me: typeof all[number]) => { for (const { m } of me.soft) { m.geometry.computeBoundingSphere(); m.geometry.computeBoundingBox(); m.userData.refat?.() } }

  const home = (): Glide | null => {
    const from = all.map(a => a.now)
    if (all.every(a => a.now.head.distanceTo(a.H) < 0.0005)) return null
    // the joints turn back together, or one arm after the other if the screens would meet on the way
    const put = (turns: number[][], t: number) => all.forEach((a, i) => {
      const [start, end] = turns[i], k = 1 - (1 - Math.cos(Math.PI * Math.min(1, Math.max(0, (t - start) / (end - start))))) / 2, f = from[i]
      const elbow = turn(a.E.clone().sub(a.P), f.low * k).add(a.P)
      a.now = k === 0 ? a.rest : { low: f.low * k, high: f.high * k, yaw: f.yaw * k, elbow, head: turn(a.H.clone().sub(a.E), f.high * k).add(elbow) }
    })
    const ways = [{ secs: 1.2, turns: all.map(() => [0, 1]) }, ...[0, 1].map(first => ({ secs: 1.9, turns: all.map((_, i) => i === first ? [0, 0.58] : [0.42, 1]) }))]
    const best = ways.map(w => {
      let worst = 0
      for (let t = 0; t <= 1; t += 0.04) { put(w.turns, t); worst = Math.max(worst, ...all.map(a => clashOf(a, a.now))) }
      return { ...w, worst }
    }).reduce((a, b) => b.worst < a.worst - 0.003 ? b : a)
    return { secs: best.secs, play: t => { put(best.turns, t); for (const a of all) { a.apply(); if (t >= 1) settle(a) } } }
  }

  const arms = all.map(me => {
    const clash = (q: Pose) => clashOf(me, q)
    return {
      monitor: me.monitor, arm: me.d.arm,
      head: () => me.now.head.clone(),
      drag(from: V, dx: number, dz: number) {
        const goal = me.solve(from.clone().add(new THREE.Vector2(dx, dz))).head
        for (let i = 0; i < 80; i++) {
          const to = goal.clone().sub(me.now.head)
          if (to.length() < 0.0005) break
          to.clampLength(0, STEP)
          const bad = Math.max(0.002, clash(me.now))    // already touching (as set up): it may only get better
          const next = [0, 0.5, -0.5, 1, -1, 1.35, -1.35].map(a => turn(to, a).multiplyScalar(Math.cos(a)))   // blocked: slide along what's in the way
            .map(s => me.solve(me.now.head.clone().add(s))).find(q => q.head.distanceTo(me.now.head) > 0.0002 && Math.abs(q.low) < 2.6 && clash(q) <= bad)
          if (!next) break
          me.now = next
        }
        me.apply()
      },
      settle: () => settle(me),
      light: () => { if (!me.d.rides.includes('desk_lightbar')) return null; const c = turn(new THREE.Vector2(0, 0).sub(me.H), me.now.yaw).add(me.now.head); return { x: c.x, z: c.y } },
    } satisfies Arm
  })
  return { arms, home }
}
