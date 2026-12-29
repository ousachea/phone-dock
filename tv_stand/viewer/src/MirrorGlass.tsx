import { useEffect, useMemo } from 'react'
import * as THREE from 'three'
import { createPortal, useFrame, useThree } from '@react-three/fiber'
import { Reflector } from 'three/examples/jsm/objects/Reflector.js'

/** A real reflection just in front of the glass part (and its frame's lip), which faces -X. It lives beside the model instead of in it,
 *  because the highlight, fade and hide code expects every mesh there to have a standard material. */
export function MirrorGlass({ glass }: { glass: THREE.Mesh }) {
  const scene = useThree(s => s.scene)
  const { mirror, local } = useMemo(() => {
    glass.geometry.computeBoundingBox()
    const b = glass.geometry.boundingBox!, size = b.getSize(new THREE.Vector3()), c = b.getCenter(new THREE.Vector3())
    const mirror = new Reflector(new THREE.PlaneGeometry(size.z, size.y), { color: new THREE.Color(0.5, 0.5, 0.5),   // half in linear light: the reflection keeps its own colours
      textureWidth: 512, textureHeight: 2048, multisample: 4 })
    mirror.matrixAutoUpdate = false
    mirror.raycast = () => {}
    return { mirror, local: new THREE.Matrix4().makeRotationY(-Math.PI / 2).setPosition(b.min.x - 0.0032, c.y, c.z) }
  }, [glass])
  useEffect(() => () => { mirror.geometry.dispose(); mirror.dispose() }, [mirror])
  useFrame(() => {
    let shown = !(glass.material as THREE.Material).transparent
    for (let o: THREE.Object3D | null = glass; o && shown; o = o.parent) shown = o.visible
    mirror.visible = shown
    glass.updateWorldMatrix(true, false)
    mirror.matrix.multiplyMatrices(glass.matrixWorld, local)
    mirror.matrixWorldNeedsUpdate = true
  })
  return createPortal(<primitive object={mirror} />, scene)
}
