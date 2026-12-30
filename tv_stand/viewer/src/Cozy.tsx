import { useMemo } from 'react'
import * as THREE from 'three'
import { RoundedBox } from '@react-three/drei'
import { hash, veneer } from './wood'

// The bought things that make the room cozy: cream, linen and walnut. Only looked at, never picked. Metres, y up, each drawn standing on the floor facing +z.

const noPick = () => null
type V3 = [number, number, number]
const LINEN = '#dccfb9', CREAM = '#efe6d6', BLACK = '#1f1e1d'
const Box = ({ size, at, color, wood, turn }: { size: V3; at: V3; color?: string; wood?: boolean; turn?: V3 }) =>
  <mesh position={at} rotation={turn} raycast={noPick}><boxGeometry args={size} />{wood ? <meshStandardMaterial map={veneer('walnut')} roughness={0.55} /> : <meshStandardMaterial color={color} roughness={0.8} />}</mesh>
const Soft = ({ size, at, r, color = LINEN, turn }: { size: V3; at: V3; r: number; color?: string; turn?: V3 }) =>
  <RoundedBox args={size} radius={r} smoothness={4} position={at} rotation={turn} raycast={noPick}><meshStandardMaterial color={color} roughness={0.95} /></RoundedBox>
const Rod = ({ r, h, at, color = BLACK, r2 = r, turn }: { r: number; h: number; at: V3; color?: string; r2?: number; turn?: V3 }) =>
  <mesh position={at} rotation={turn} raycast={noPick}><cylinderGeometry args={[r, r2, h, 32]} /><meshStandardMaterial color={color} roughness={0.6} /></mesh>

/** a plant: leaves fanned round the stem, n of them, up to h above the pot */
function Plant({ pot, h, n, leaf }: { pot: [r: number, h: number]; h: number; n: number; leaf: number }) {
  const leaves = useMemo(() => {
    const m = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 12, 8), new THREE.MeshStandardMaterial({ roughness: 0.6 }), n), o = new THREE.Object3D()
    for (let i = 0; i < n; i++) {
      const up = (i + 0.6) / n, a = i * 2.4, out = leaf * (1.15 - up * 0.55)
      o.position.set(Math.cos(a) * out, pot[1] + h * (0.25 + 0.75 * up), Math.sin(a) * out)
      o.rotation.set(0, -a, 0.35 + up * 0.6 + hash(i, 9) * 0.2, 'YXZ')
      o.scale.set(leaf, leaf * 0.05, leaf * 0.42); o.updateMatrix()
      m.setMatrixAt(i, o.matrix); m.setColorAt(i, new THREE.Color().setHSL(0.29 + hash(i, 4) * 0.05, 0.34, 0.24 + hash(i, 6) * 0.1))
    }
    m.raycast = noPick
    return m
  }, [pot, h, n, leaf])
  return <><Rod r={pot[0]} r2={pot[0] * 0.78} h={pot[1]} at={[0, pot[1] / 2, 0]} color="#d8c4a6" /><Rod r={pot[0] * 0.12} h={h} at={[0, pot[1] + h / 2, 0]} color="#5d4a35" /><primitive object={leaves} /></>
}
const FLOOR_POT: [number, number] = [0.15, 0.28]

/** a floor lamp with a linen shade, 1.55 m high */
function FloorLamp({ night }: { night: boolean }) {
  return (
    <>
      <Rod r={0.14} h={0.025} at={[0, 0.0125, 0]} /><Rod r={0.011} h={1.35} at={[0, 0.7, 0]} />
      <mesh position={[0, 1.42, 0]} raycast={noPick}><cylinderGeometry args={[0.15, 0.2, 0.26, 40, 1, true]} />
        <meshStandardMaterial color={CREAM} emissive="#ffc27a" emissiveIntensity={night ? 1.1 : 0.08} side={THREE.DoubleSide} roughness={0.9} /></mesh>
      <pointLight position={[0, 1.42, 0]} intensity={night ? 1.5 : 0} distance={5} color="#ffb56b" />
    </>
  )
}

/** a soft runner beside the bed, 1.4 x 0.5 m */
const Runner = () => <>
  <Box size={[1.4, 0.012, 0.5]} at={[0, 0.006, 0]} color="#e6dbc6" />
  {[-0.56, -0.5, 0.5, 0.56].map(x => <Box key={x} size={[0.025, 0.013, 0.5]} at={[x, 0.0066, 0]} color="#b98f62" />)}
</>

/** a laundry basket with two sections, 50 x 32 x 62 cm */
const Laundry = () => <>
  {[-0.125, 0.125].map(x => <Soft key={x} size={[0.245, 0.58, 0.31]} at={[x, 0.31, 0.16]} r={0.02} />)}
  {[-0.125, 0.125].map(x => <Rod key={x} r={0.008} h={0.1} at={[x, 0.5, 0.32]} turn={[0, 0, Math.PI / 2]} color="#8a6a48" />)}
  <Box wood size={[0.5, 0.018, 0.32]} at={[0, 0.611, 0.16]} />
</>

/** by the front door: a shoe cabinet only 17 cm deep, and a rail with hooks over it. 80 cm wide */
const Entry = () => <>
  <Box size={[0.8, 0.98, 0.16]} at={[0, 0.57, 0.08]} color={CREAM} /><Box wood size={[0.82, 0.02, 0.17]} at={[0, 1.07, 0.085]} />
  {[0.33, 0.81].map(y => <group key={y}><Box size={[0.76, 0.455, 0.006]} at={[0, y, 0.163]} color="#f7f1e5" /><Rod r={0.012} h={0.02} at={[0, y + 0.17, 0.17]} turn={[Math.PI / 2, 0, 0]} /></group>)}
  <Soft size={[0.2, 0.025, 0.12]} at={[-0.24, 1.09, 0.085]} r={0.01} color="#b9835c" />
  <Box wood size={[0.8, 0.1, 0.018]} at={[0, 1.68, 0.009]} />
  {[-0.3, -0.15, 0, 0.15, 0.3].map(x => <Rod key={x} r={0.008} h={0.05} at={[x, 1.67, 0.04]} turn={[Math.PI / 2 - 0.3, 0, 0]} />)}
  <Soft size={[0.26, 0.3, 0.07]} at={[0.24, 1.42, 0.06]} r={0.03} color="#a98a63" /><Rod r={0.004} h={0.13} at={[0.17, 1.6, 0.05]} turn={[0, 0, -0.5]} color="#8a6a48" /><Rod r={0.004} h={0.13} at={[0.29, 1.6, 0.05]} turn={[0, 0, -0.1]} color="#8a6a48" />
</>

/** two framed prints, 40 x 50 cm, for a wall facing +z */
export const Prints = () => <>
  {([[-0.24, '#c08a62', '#e0b98f'], [0.24, '#7c8a6a', '#b9835c']] as const).map(([x, a, b], i) => <group key={x} position={[x, 0, 0]}>
    <Box wood size={[0.4, 0.5, 0.025]} at={[0, 0, 0.013]} /><Box size={[0.365, 0.465, 0.004]} at={[0, 0, 0.026]} color="#f3ecdf" />
    <mesh position={[0, i ? 0.05 : -0.03, 0.029]} raycast={noPick}><circleGeometry args={[0.1, 40]} /><meshStandardMaterial color={a} roughness={0.9} /></mesh>
    <mesh position={[i ? 0.03 : 0.04, i ? -0.09 : 0.09, 0.0295]} raycast={noPick}><circleGeometry args={[0.06, 40, 0, i ? Math.PI : Math.PI * 2]} /><meshStandardMaterial color={b} roughness={0.9} /></mesh>
  </group>)}
</>

/** Everything that stands on the floor, in the room's frame. w: the room's width; end: z of the window wall; bed: z of the bed's middle.
 *  Kept clear: 90 cm in front of both rack mirrors, both doors and the way round the bed. */
export function Cozy({ w, end, bed, night }: { w: number; end: number; bed: number; night: boolean }) {
  const right = w / 2 - 0.02, toLeft = -Math.PI / 2
  return (
    <group name="cozy">
      {/* the lamp in the corner, between the clothes rack and the drying rack */}
      <group position={[0.27 - w / 2, 0, end - 0.3]}><FloorLamp night={night} /></group>
      {/* a runner on each side of the bed */}
      {[-1, 1].map(k => <group key={k} position={[-0.72, 0, bed + k * 1.19]}><Runner /></group>)}
      {/* along the right wall: laundry by the bathroom, a tall plant past the TV, the entry spot in the passage */}
      <group position={[right, 0, 0.32]} rotation-y={toLeft}><Laundry /></group>
      <group position={[right - 0.35, 0, 2.55]}><Plant pot={FLOOR_POT} h={0.85} n={17} leaf={0.17} /></group>
      <group position={[right, 0, -1]} rotation-y={toLeft}><Entry /></group>
    </group>
  )
}
