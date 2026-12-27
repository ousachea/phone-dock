import { useMemo, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'

const CENTER_Y = 1.1, HALF = [0.54, 0.285]   // the LED strip's loop on the back of the TV, metres
const SHELVES = [[0.332, 0.219, 0.35], [0.582, 0.232, 0.24]]   // underside of each slot-in shelf, the drop to the shelf below, and that shelf's depth, metres
const SPEED = 0.08                             // colour turns a second

/** The LED strip's moving rainbow: a glow on the wall behind the TV and on the board under each slot-in shelf, and the LEDs themselves (strips and PC fans) in step with it.
 *  at: the TV's middle height and just in front of the wall; on: show the wall glow (only while the stand is parked at the wall); shelfOn: the glow under the shelves; tint: colour the LEDs (not in the heatmap) */
export function RgbGlow({ leds, at = [CENTER_Y, -0.118], on, shelfOn, tint, animOn }: { leds: THREE.Mesh[]; at?: [y: number, z: number]; on: boolean; shelfOn: boolean; tint: boolean; animOn: boolean }) {
  const mesh = useRef<THREE.Mesh>(null), shelves = useRef<THREE.Group>(null)
  const mat = useMemo(() => new THREE.ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: { turn: { value: 0 }, k: { value: 0 }, half2: { value: new THREE.Vector2(...HALF) } },
    vertexShader: 'varying vec2 p; void main() { p = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `varying vec2 p; uniform float turn, k; uniform vec2 half2;
      void main() {
        float d = length(max(abs(p) - half2, 0.0));                    // distance out from the strip
        float hue = atan(p.y, p.x) / 6.28318 + turn;
        vec3 c = clamp(abs(mod(hue * 6.0 + vec3(0.0, 4.0, 2.0), 6.0) - 3.0) - 1.0, 0.0, 1.0);
        gl_FragColor = vec4(mix(c, vec3(1.0), 0.12), k * 0.95 * pow(max(0.0, 1.0 - d / 0.5), 2.0));
      }`,
  }), [])
  const shelfMat = useMemo(() => new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { turn: mat.uniforms.turn },   // same colours at the same time
    vertexShader: 'varying vec2 p; varying float gain; void main() { p = uv; gain = abs(modelMatrix[1][1]) > 0.5 ? 0.8 : 0.45; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `varying vec2 p; varying float gain; uniform float turn;   // gain: the shelf below catches less light than the board
      void main() {
        float hue = p.x * 0.6 + turn;
        vec3 c = clamp(abs(mod(hue * 6.0 + vec3(0.0, 4.0, 2.0), 6.0) - 3.0) - 1.0, 0.0, 1.0);
        gl_FragColor = vec4(mix(c, vec3(1.0), 0.12), gain * pow(p.y, 1.3) * smoothstep(0.0, 0.06, min(p.x, 1.0 - p.x)));   // fades down from the strip
      }`,
  }), [mat])
  useFrame((_, dt) => {
    const u = mat.uniforms
    if (animOn) u.turn.value = (u.turn.value + dt * SPEED) % 1
    u.k.value = animOn ? THREE.MathUtils.damp(u.k.value, on ? 1 : 0, on ? 2 : 12, dt) : on ? 1 : 0
    if (mesh.current) mesh.current.visible = u.k.value > 0.01
    if (shelves.current) shelves.current.visible = shelfOn
    if (tint) for (const led of leds) (led.material as THREE.MeshStandardMaterial).color.setHSL(u.turn.value, 1, 0.6)
  })
  return (
    <>
      <mesh ref={mesh} material={mat} position={[0, ...at]} raycast={() => null}>
        <planeGeometry args={[2.1, 1.6]} />
      </mesh>
      <group ref={shelves}>
        {SHELVES.map(([top, drop, deep]) => (
          <group key={top}>
            <mesh material={shelfMat} position={[0, top - drop / 2, -0.019]} raycast={() => null}>
              <planeGeometry args={[0.9, drop]} />
            </mesh>
            <mesh material={shelfMat} position={[0, top - drop + 0.001, 0.03 + deep / 2]} rotation-x={-Math.PI / 2} raycast={() => null}>
              <planeGeometry args={[0.9, deep]} />
            </mesh>
          </group>
        ))}
      </group>
    </>
  )
}
