import { useEffect, useMemo, useRef, useState } from 'react'
import * as THREE from 'three'
import { createPortal, useFrame, useThree, type ThreeEvent } from '@react-three/fiber'
import { Html, Line, useGLTF } from '@react-three/drei'
import type { OrbitControls as OrbitControlsImpl } from 'three/examples/jsm/controls/OrbitControls.js'
import { DESK, WOODED, spotOf } from './types'
import type { Drill, Focus, Hover, ModelData, PartInfo, PartRow } from './types'
import { heatColor, screwStress, stressFor } from './heat'
import { lineup, screwLength, toViewer, capHead, screwDia } from './hardware'
import { cm, toCm } from './units'
import { RgbGlow } from './RgbGlow'
import { MirrorGlass } from './MirrorGlass'
import { addWeave, addWood, setWood, WOVEN, type Wood } from './wood'
import { addScreen } from './screens'
import { makeArms, type Arm, type Glide } from './arms'

interface Props {
  ver: string
  /** the model file: ver, or one of the desk's layouts */
  file: string
  data: ModelData
  apart: boolean
  animOn: boolean
  tilt: number
  selected: THREE.Mesh | null
  activeScrew: number | null
  focus: Focus | null
  showScrews: boolean
  isolated: THREE.Mesh | null
  heat: boolean
  finish: Finish
  /** board finish (Wall style) */
  wood: Wood
  room: boolean
  /** groups to hide (see HIDE_GROUPS), to see the frame behind them */
  hidden: HideGroup[]
  /** TV height setting: how far the TV, hangers, bars and PC shelf sit below the top setting, mm (0, -40, -80) */
  dz: number
  onIsolate: (m: THREE.Mesh) => void
  /** right click on an add-on: take it away */
  onRemove: (g: HideGroup) => void
  onHover: (h: Hover | null) => void
  onTvClick: () => void
  onScrew: (i: number) => void
  /** a monitor was swung on its arm (true) or is back in its place */
  onSwing: (moved: boolean) => void
  /** changes when the monitors should go back */
  armsHome: number
  onParts: (rows: PartRow[]) => void
  /** the rack's drawer is pulled out */
  drawerOpen: boolean
  /** which TV mount is fitted: the custom hangers or a standard wall-mount kit */
  mount: 'hangers' | 'standard'
  /** camera button presses: zoom or a preset angle; n changes on every press */
  cam: StandCam | null
  /** take-apart layout: 'exploded' (parts back off their joints) or 'list' (laid out flat on the floor) */
  view: 'exploded' | 'list'
}

// the hide switches: each hides its part and the devices, cables and fittings that go with it
/** frame finishes: stainless as built, or a powder coat (common, any fabricator can do it) */
export const FINISHES = {
  stainless: { label: 'Original finish', color: null, metalness: 0, roughness: 0 },
  black: { label: 'Matte black', color: '#1d1e21', metalness: 0.2, roughness: 0.75 },
  white: { label: 'White', color: '#e9e8e4', metalness: 0.05, roughness: 0.6 },
  gunmetal: { label: 'Gunmetal', color: '#4a4f57', metalness: 0.7, roughness: 0.4 },
  brass: { label: 'Brushed brass', color: '#b8955a', metalness: 0.9, roughness: 0.35 },
  blue: { label: 'Blue', color: '#2f5d9e', metalness: 0.15, roughness: 0.55 },
  red: { label: 'Red', color: '#b8322c', metalness: 0.15, roughness: 0.55 },
  green: { label: 'Green', color: '#3f7a4c', metalness: 0.15, roughness: 0.55 },
} as const
export type Finish = keyof typeof FINISHES

/** how much further back the camera sits on a tall, narrow screen (a phone held upright), so wide things still fit */
function fitK(camera: THREE.Camera) {
  const a = (camera as THREE.PerspectiveCamera).aspect ?? 1
  return a < 1 ? Math.min(2.6, 1.1 / a) : 1
}

/** 1 where the detail panel sits at the left (wide screens): framed parts shift right to clear it; 0 on phones */
const sidePanel = (camera: THREE.Camera) => (fitK(camera) > 1 ? 0 : 1)

/** the eyes of someone in the desk chair (metres), the point they look at, and how wide they see */
/** where to go back to on standing up, and the zoom while seated */
type Seat = { target: THREE.Vector3; pos: THREE.Vector3; fov: number; inRoom?: boolean }
/** the view a model leaves behind for the next one (see framed) */
let kept: { ver: string; seat: Seat | null; fly: { target: THREE.Vector3; pos: THREE.Vector3 } | null } | null = null
const EYE = new THREE.Vector3(0, 1.17, 0.6), GAZE = new THREE.Vector3(0, 1.32, -0.2), FOV = 35, SEAT_FOV = 74

export type CamCmd = 'sit' | 'bed' | 'walk' | 'in' | 'out' | keyof typeof VIEWS
/** a camera button press; n changes on every press. at: the pose, for 'bed' and 'walk' */
export type StandCam = { cmd: CamCmd; n: number; at?: { target: THREE.Vector3; pos: THREE.Vector3 } }
/** preset angles: the direction from the target to the camera (viewer axes: x right, y up, z towards the TV's front) */
export const VIEWS = {
  angle: { label: '3/4', dir: [-1.6, 0.9, 2.4] },
  front: { label: 'Front', dir: [0, 0.12, 1] },
  side: { label: 'Side', dir: [1, 0.12, 0] },
  back: { label: 'Back', dir: [0, 0.12, -1] },
  top: { label: 'Top', dir: [0, 1, 0.02] },
} as const

export const HIDE_GROUPS = {
  tv: ['tv', 'tv_cable'],
  // the two TV mounts: App hides whichever one isn't chosen (no button of their own)
  mount_hangers: ['hanger_l', 'hanger_r', 'vesa_knobs', 'lock_knobs'],
  mount_std: ['std_plate', 'std_bolts', 'std_arms', 'std_tv_bolts'],
  console: ['tray', 'tray_screws', 'cable_channel', 'channel_screws', 'console', 'console_cable'],   // the T-bar rail is structural: stays
  pc: ['pc_shelf', 'itx_pc', 'itx_pc_cable'],
  brackets: ['power_strip_bracket', 'modem_bracket', 'power_strip', 'modem', 'router', 'modem_cable', 'router_cable', 'power_cord'],
  // add-ons of the Wall style, each with its own switch (ADDONS)
  acc_shelves: ['acc_bracket_lower', 'acc_bracket_upper', 'acc_shelf_lower', 'acc_shelf_upper', 'acc_soundbar'],
  acc_hooks: ['acc_hook_pad', 'acc_hook_set', 'acc_pad', 'acc_headset'],
  acc_devices: ['acc_macbook', 'acc_iphone', 'acc_phone_stand', 'acc_magicpad', 'acc_tablet_stand', 'acc_note10', 'acc_note20', 'acc_pixel', 'acc_phone_rack', 'acc_charger'],
  acc_gear: ['acc_screws', 'acc_modem', 'acc_router', 'acc_strip'],
  acc_pc: ['acc_pc'],
  acc_light: ['acc_led'], acc_usb_led: ['acc_usb_led'], acc_glow: ['acc_glow_lower', 'acc_glow_upper'], acc_usb_shelf: ['acc_usb_shelf'],
  // one group per cable: App hides each one with the device it plugs into
  acc_cables: ['acc_lan_modem', 'acc_power_modem', 'acc_power_router', 'acc_power_main', 'desk_power_dock', 'desk_power_main', 'desk_power_main_2', 'desk_lan_wall', 'desk_lan_dock', 'desk_power_switch', 'desk_sleeve_l', 'desk_sleeve_r'], acc_raceway: ['desk_raceway'], acc_tray: ['desk_tray_l', 'desk_tray_r'], acc_gamepad: ['desk_pad', 'desk_pad_dock'], acc_gamepad_usb: ['desk_usb_pad'], acc_small: ['desk_mug', 'desk_coaster', 'desk_remotes'], acc_footrest: ['desk_footrest'], acc_lan_walltv: ['desk_lan_tv'], acc_lan_ps4: ['desk_lan_ps4'], acc_straps_arms: ['desk_straps_arms'], acc_straps_laptop: ['desk_straps_laptop'], acc_straps_dell: ['desk_straps_dell'], acc_lan_console: ['acc_lan_console'], acc_lan_pc: ['acc_lan_pc'], acc_lan_tv: ['acc_lan_tv'],
  // the clothes rack
  acc_work: ['rack_work'], acc_gym: ['rack_gym'], acc_shirts: ['rack_shirts'], acc_trousers: ['rack_trousers'], acc_shoes: ['rack_shoes'],
  // the drying rack
  acc_wet: ['dry_shirts', 'dry_towels', 'dry_trousers', 'dry_small'],
  // the desk room
  acc_screens: ['monitor_arm_l', 'monitor_arm_r', 'monitor_l', 'monitor_r'], acc_laptop: ['desk_laptop', 'desk_laptop_arm'], acc_chair: ['chair'], acc_dell: ['desk_dell'], acc_touch: ['desk_touch'], acc_tower: ['desk_pc', 'desk_pc_mount'], acc_dell_hdmi: ['desk_hdmi_dell'], acc_dell_power: ['desk_power_dell'], acc_touch_cables: ['desk_usb_touch'], acc_touch_power: ['desk_power_touch'], acc_tower_power: ['desk_power_pc', 'desk_lan_pc'],
  acc_bar: ['desk_soundbar', 'desk_sub'], acc_bar_cable: ['desk_power_soundbar', 'desk_aux_sub'], acc_aux: ['desk_aux_soundbar'], acc_homepod: ['desk_homepod'], acc_homepod_power: ['desk_power_homepod'], acc_ps4: ['desk_ps4', 'desk_ps4_mount'], acc_phones: ['desk_iphone', 'desk_note10', 'desk_note20', 'desk_pixel', 'desk_phone_station'], acc_phones_usb: ['desk_usb_phones', 'desk_power_station'], acc_watch: ['desk_watch', 'desk_watch_2', 'desk_watch_3', 'desk_watch_stand', 'desk_watch_charger'], acc_watch_usb: ['desk_usb_watch'], acc_ps4_hdmi: ['desk_hdmi_ps4'], acc_ps4_power: ['desk_power_ps4'], acc_walltv: ['desk_tv', 'desk_tv_mount', 'desk_tv_channel'], acc_walltv_power: ['desk_power_tv'], acc_walllight: ['desk_tv_led'], acc_lightbar: ['desk_lightbar'], acc_lightbar_usb: ['desk_usb_lightbar'], acc_walllight_usb: ['desk_usb_led'], acc_walltv_pc: ['desk_hdmi_tv'], acc_walltv_bar: ['desk_hdmi_soundbar'],
  acc_screen_cables: ['desk_hdmi_l', 'desk_hdmi_r', 'desk_power_l', 'desk_power_r'], acc_laptop_cable: ['desk_usb_laptop'],
  acc_hdmi_console: ['acc_hdmi_console'], acc_hdmi_pc: ['acc_hdmi_pc'], acc_hdmi_soundbar: ['acc_hdmi_soundbar'],
  acc_power_console: ['acc_power_console'], acc_power_pc: ['acc_power_pc'], acc_power_tv: ['acc_power_tv'], acc_power_soundbar: ['acc_power_soundbar'],
  acc_power_charger: ['acc_power_charger'], acc_usb_charge: ['acc_usb_charge'],
}
export const ADDONS = [['acc_work', 'Work', 'the work shirts, undershirts and trousers'], ['acc_gym', 'Gym', 'the gym T-shirts and shorts'], ['acc_shirts', 'Shirts', 'the other 13 shirts'], ['acc_trousers', 'Trousers', 'the other 7 pairs of trousers'], ['acc_shoes', 'Shoes', 'the 3 pairs of shoes'], ['acc_wet', 'Wet laundry', 'the wet laundry'], ['acc_screens', 'Monitors', 'the two 27" monitors and their arms'], ['acc_lightbar', 'Light bar', 'the monitor light bar'], ['acc_dell', 'Dell', 'the Dell monitor'], ['acc_touch', 'Touch', 'the touch monitor'], ['acc_tower', 'PC', 'the ITX PC'], ['acc_laptop', 'Laptop', 'the laptop'], ['acc_bar', 'Soundbar', 'the soundbar and its subwoofer'], ['acc_homepod', 'HomePod', 'the HomePod mini'], ['acc_ps4', 'PS4', 'the PS4'], ['acc_phones', 'Phones', 'the four phones and their charging station'], ['acc_watch', 'Watches', 'the watches and their stand'], ['acc_gamepad', 'Controller', 'the PS4 controller and its charger'], ['acc_small', 'Mug, remotes', 'the mug, coaster and remote holder'], ['acc_footrest', 'Footrest', 'the footrest'], ['acc_raceway', 'Raceway', 'the cable raceway behind the desk'], ['acc_tray', 'Cable tray', 'the cable trays under the desk'], ['acc_walltv', 'TV', 'the wall TV'], ['acc_walllight', 'Light', 'the RGB light behind the TV'], ['acc_chair', 'Chair', 'the chair'],
  ['acc_shelves', 'Shelves', 'two slot-in shelves'], ['acc_hooks', 'Hooks', 'controller and headset hooks'],
  ['acc_pc', 'PC', 'the PC'], ['acc_devices', 'Devices', 'the laptop, tablet, phones and their charger'], ['acc_gear', 'Wi-Fi', 'the modem, router and power strip behind the panel'], ['acc_cables', 'Cables', 'all the cables'], ['acc_light', 'Light', 'the RGB lights on the TV and shelves']] as const
export type HideGroup = keyof typeof HIDE_GROUPS

const HEIGHT_SCREWS = /^(Crossbar|Lower rail|Hanger)/   // screws that move with the TV height

interface Part {
  o: THREE.Object3D; base: THREE.Vector3; offH: THREE.Vector3; offV: THREE.Vector3; rank: number
  q0: THREE.Quaternion; groundQ: THREE.Quaternion; groundPos: THREE.Vector3   // list view: lying flat on the floor
  /** casters only: rolling order, swivel axis and outward direction */
  caster?: { i: number; pivot: THREE.Vector3; sx: number; sz: number }
}

/** List view: every part laid flat on the floor (thinnest side down, longest side across), in build order,
 *  in rows running from just in front of the screw lineup towards the viewer. Sets each part's spot and
 *  returns where its step tag goes. */
function layoutGround(parts: Part[]) {
  const W = 4.8, GAP = 0.1, ROW_GAP = 0.16, MIN_CELL = 0.4
  const R = (axis: THREE.Vector3, a: number) => new THREE.Quaternion().setFromAxisAngle(axis, a)
  const boxOf = (m: THREE.Mesh, q: THREE.Quaternion) =>
    m.geometry.boundingBox!.clone().applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(), q, m.scale))
  const items = parts.filter(q => q.o.name !== 'bolts' && (q.o as THREE.Mesh).isMesh).map(q => {
    const m = q.o as THREE.Mesh
    m.geometry.computeBoundingBox()
    const d = boxOf(m, q.q0).getSize(new THREE.Vector3())
    let g = q.q0.clone()
    if (d.x <= d.y && d.x <= d.z) g = R(new THREE.Vector3(0, 0, 1), Math.PI / 2).multiply(g)        // thinnest side down
    else if (d.z <= d.y && d.z <= d.x) g = R(new THREE.Vector3(1, 0, 0), -Math.PI / 2).multiply(g)
    if (boxOf(m, g).getSize(new THREE.Vector3()).z > boxOf(m, g).getSize(new THREE.Vector3()).x) g = R(new THREE.Vector3(0, 1, 0), Math.PI / 2).multiply(g)
    const box = boxOf(m, g)
    return { q, g, box, sz: box.getSize(new THREE.Vector3()) }
  }).sort((a, b) => a.q.rank - b.q.rank || a.q.o.name.localeCompare(b.q.o.name))

  const rows: (typeof items)[] = [[]]
  let x = 0
  for (const it of items) {
    const w = Math.max(it.sz.x, MIN_CELL)
    if (x > 0 && x + w > W) { rows.push([]); x = 0 }
    rows[rows.length - 1].push(it); x += w + GAP
  }
  const tags: { part: Part; step: number; at: [number, number, number] }[] = []
  const steps = [...new Set(items.map(it => it.q.rank))].sort((a, b) => a - b)
  const depthOf = (row: typeof items) => Math.max(...row.map(it => it.sz.z))
  const START = -(rows.reduce((d, r) => d + depthOf(r), 0) + ROW_GAP * (rows.length - 1)) / 2   // centred where the stand stood
  let z = START
  for (const row of rows) {
    const depth = depthOf(row)
    const width = row.reduce((w, it) => w + Math.max(it.sz.x, MIN_CELL), 0) + GAP * (row.length - 1)
    let cx = -width / 2
    for (const it of row) {
      const w = Math.max(it.sz.x, MIN_CELL)
      const cell = new THREE.Vector3(cx + w / 2, it.sz.y / 2 + 0.001, z + depth / 2)
      const world = cell.clone().sub(it.box.getCenter(new THREE.Vector3()))     // the part's origin, so its box lands in the cell
      const parent = it.q.o.parent!
      it.q.groundPos = parent.worldToLocal(world)
      it.q.groundQ = parent.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(it.g)
      if (!it.q.caster?.i)   // one tag for the set of casters: four would overlap
        tags.push({ part: it.q, step: steps.indexOf(it.q.rank) + 1, at: [cell.x, 0.003, z + depth / 2 + it.sz.z / 2 + 0.05] })
      cx += w + GAP
    }
    z += depth + ROW_GAP
  }
  return { tags, center: new THREE.Vector3(0, 0, (START + z) / 2), size: Math.max(z - START, W * 0.62) }
}

// assembly order (name prefix -> stage): parts arrive stage by stage, as you'd build it
const STAGES: Record<string, number> = {
  ledge_bar_low: 0, ledge_top: 0.2, ledge_screws_top: 0.4, ledge_strip: 0.6, ledge_cord: 0.6, ledge_bar_up: 1, ledge_upper_board: 1.2, ledge_screws_upper: 1.4, ledge_end: 2, ledge_feet: 2.5, ledge_box: 3, ledge_pads: 3, ledge_led: 1.6, ledge_usb: 3.2, ledge_usb_leads: 3.4, ledge_hooks: 6, ledge_bottle: 7, ledge_book: 7, ledge_headphones: 7, ledge_raceway: 3, ledge_arm: 4, ledge_charger: 5, ledge_leads: 5, ledge_tray: 6, ledge_phones: 7, ledge_tablet: 7, ledge_toys: 7,
  van_side: 0, van_feet: 0.5, van_bar: 1, van_top: 2, van_screws: 2.5, van_cheeks: 3, van_brackets: 3, van_slides: 3.5, van_drawer: 4, van_mirror: 5, van_tray: 5, van_things: 5.5, van_stool: 6,
  dry_side: 0, dry_low_bar: 1, dry_rods: 1.5, dry_rail: 2, dry_shirts: 5, dry_towels: 4, dry_trousers: 4, dry_small: 4,
  rack_base: 0, rack_shelf_bottom: 0.7, rack_side: 1.3, rack_rail: 2, rack_screws: 2.5, rack_shelf_top: 3, rack_short_post: 2, rack_screws_shelf: 3.2, rack_shoe_shelf: 3.2, rack_drawer: 4, rack_drawer_slides: 3.2, rack_mirror: 3.6, rack_divider: 3.2, rack_work: 4, rack_gym: 4, rack_shirts: 4, rack_trousers: 4, rack_shoes: 4,
  desk_frame: 0, desk_beam: 1, desk_top: 2, desk_tray: 3, desk_sleeve: 12, desk_straps: 12.5, desk_raceway: 3.5, desk_lightbar: 10, desk_strip: 4, desk_dock: 4, monitor_arm: 6, monitor_l: 7, monitor_r: 7, desk_mat: 8, desk_soundbar: 8, desk_sub: 8, desk_dell: 7, desk_homepod: 9, desk_charger: 5, desk_switch: 4, desk_pad_dock: 9, desk_pad: 10, desk_remotes: 10, desk_coaster: 9, desk_mug: 10, desk_footrest: 11, desk_phone_station: 9, desk_iphone: 10, desk_note10: 10, desk_note20: 10, desk_pixel: 10, desk_watch_stand: 9, desk_watch_charger: 9.5, desk_watch: 10, desk_watch_2: 10, desk_watch_3: 10, desk_ps4: 9, desk_ps4_mount: 4, desk_tv_mount: 4, desk_tv_channel: 4, desk_tv: 11, desk_tv_led: 11, desk_laptop_arm: 9.5, desk_laptop: 10, desk_touch: 9, desk_pc: 9, desk_hdmi: 12, desk_power: 12, desk_usb: 12, desk_lan: 12, desk_aux: 12, chair: 13,
  front_frame: 0, side_frame: 0, back_frame: 0, joint_spacers: 0, bracket_screws: 1.5, pc_shelf: 7.5, front_leg: 0, back_leg: 0, hub: 0, leg_: 0, foot_: 0, junction: 0,
  post: 1, caster: 1, shelf_rail: 2, lower_shelf: 3, tray_holder: 3, tray_rail: 3.5, tray_screws: 3.7, tray: 4, channel_screws: 6.3, frame: 0, foot: 0.5, lower_bar: 2, back_panel: 3, cabinet: 3.5, cabinet_glass: 4.5, tv_plate: 6, mount_rails: 2.5, pegboard: 3, hang_bar: 3, shelf: 3.5, storage_bag: 4.5, acc_screws: 3.3, acc_bracket: 4.2, acc_shelf: 4.3, acc_hook: 4.6, acc_led: 9.5, acc_glow: 4.4, acc_lan: 12, acc_hdmi: 12, acc_power: 12, acc_usb: 12, tv_arms: 9, std_plate: 8, std_bolts: 8.2, std_arms: 9.5, std_tv_bolts: 9.7, console: 5, router: 5,
  power_strip_cradle: 5, power_strip: 6, cable_channel: 6, cable_channel_cover: 7, sleeve: 6,
  cable_spine: 2, cable_spine_cover: 7, power_strip_bracket: 2, modem_bracket: 2, leg_conduit: 6, power_cord: 7, cable_clips: 7, cable_ties: 7, cable_straps: 12, pc_bracket: 8, modem: 8, itx_pc: 9,
  pull_pin: 7, crossbar: 7, lower_rail: 7, hanger: 8, lock_knobs: 8.5, tv_arm: 9, tv: 10, vesa_knobs: 10.5,
}
const stageOf = (name: string) => {
  const k = Object.keys(STAGES).filter(p => name.startsWith(p)).sort((a, b) => b.length - a.length)[0]
  return k === undefined ? 5 : STAGES[k]
}

/** Some models carry all four casters as one mesh: split it by corner, so each one can roll on its own. */
function splitCasters(root: THREE.Object3D) {
  const all = root.getObjectByName('caster') as THREE.Mesh | undefined
  if (!all?.isMesh) return
  const geo = all.geometry.index ? all.geometry.toNonIndexed() : all.geometry, pos = geo.attributes.position
  for (const [end, sz] of [['front', 1], ['back', -1]] as const) for (const [side, sx] of [['l', -1], ['r', 1]] as const) {
    const m = all.clone(), g = new THREE.BufferGeometry(), tris: number[] = []
    for (let i = 0; i < pos.count; i += 3) if (pos.getX(i) * sx > 0 && pos.getZ(i) * sz > 0) tris.push(i, i + 1, i + 2)
    for (const [k, a] of Object.entries(geo.attributes)) {
      g.setAttribute(k, new THREE.Float32BufferAttribute(tris.flatMap(i => Array.from({ length: a.itemSize }, (_, c) => a.getComponent(i, c))), a.itemSize))
    }
    m.geometry = g
    m.name = `caster_${end}_${side}`
    all.parent!.add(m)
  }
  all.removeFromParent()
}

// Casters never leave the floor. Taking apart (u 0 -> 1): the stand lifts clear, then one after another each
// caster swivels to face outward and rolls away. Putting together plays it backwards: roll in, then settle.
const CASTER_LIFT = 0.08, CASTER_ROLL = 0.28, CASTER_MOVE = 4
const casterLift = (u: number) => CASTER_LIFT * ease(clamp01(u / 0.3))
function rollCaster(q: Part, c: NonNullable<Part['caster']>, u: number) {
  const t = clamp01((u - 0.3 - 0.1 * c.i) / 0.4), out = CASTER_ROLL * ease(clamp01((t - 0.15) / 0.85))
  const turn = new THREE.Quaternion().setFromAxisAngle(UP, c.sx * c.sz * Math.PI / 4 * ease(clamp01(t / 0.35)))   // wheels point along the diagonal
  q.o.quaternion.copy(turn).multiply(q.q0)
  q.o.position.copy(q.base).sub(c.pivot).applyQuaternion(turn).add(c.pivot)
  q.o.position.x += c.sx * out; q.o.position.z += c.sz * out
}

/** Cables are only a few mm thick: let a pointer within 7 mm of one count as on it. */
function easyPick(m: THREE.Mesh) {
  const fat = new THREE.Mesh(m.geometry, m.material)
  m.userData.refat = () => {   // again after the cable was bent
    const geo = m.geometry.clone(), pos = geo.attributes.position, n = geo.attributes.normal
    for (let i = 0; i < pos.count; i++) pos.setXYZ(i, pos.getX(i) + n.getX(i) * 0.007, pos.getY(i) + n.getY(i) * 0.007, pos.getZ(i) + n.getZ(i) * 0.007)
    geo.computeBoundingSphere(); geo.computeBoundingBox()
    fat.geometry = geo
  }
  m.userData.refat()
  m.raycast = (ray, hits) => {
    const own: THREE.Intersection[] = []
    fat.matrixWorld = m.matrixWorld
    fat.raycast(ray, own)
    for (const h of own) hits.push({ ...h, object: m })
  }
}

/** How far a screen leans down, degrees: read off its largest front-facing triangle. */
function screenAngle(m: THREE.Mesh) {
  const pos = m.geometry.attributes.position, idx = m.geometry.index, t = new THREE.Triangle(), n = new THREE.Vector3(), best = new THREE.Vector3()
  let area = 0
  for (let i = 0; i < (idx ?? pos).count; i += 3) {
    const [a, b, c] = [i, i + 1, i + 2].map(k => idx ? idx.getX(k) : k)
    t.setFromAttributeAndIndices(pos, a, b, c)
    for (const v of [t.a, t.b, t.c]) v.applyMatrix4(m.matrixWorld)
    if (t.getArea() > area && t.getNormal(n).z > 0.5) { area = t.getArea(); best.copy(n) }
  }
  return Math.round(THREE.MathUtils.radToDeg(Math.asin(-best.y))) + 0   // + 0: no minus zero
}

/** Clone the loaded scene and prepare it: per-part info, a tilt group at the pivot, take-apart offsets,
 *  a video screen on the TV, and the parts list. */
function prepare(src: THREE.Group, data: ModelData, wood: boolean) {
  const root = src.clone(true)
  splitCasters(root)
  root.updateMatrixWorld(true)
  const { specs } = data
  const keys = Object.keys(specs)
  const counts = new Map<string, PartRow>()

  root.traverse(o => {
    const m = o as THREE.Mesh
    if (!m.isMesh) return
    const name = m.name || m.parent?.name || ''
    m.userData.name = name
    if (name === 'floor') { m.raycast = () => {}; return }   // not pickable
    m.material = (m.material as THREE.MeshStandardMaterial).clone()   // own material, so only the hovered part lights up
    if (wood && (m.material as THREE.MeshStandardMaterial).name === 'walnut') addWood(m)
    if ((m.material as THREE.MeshStandardMaterial).name in WOVEN) addWeave(m)
    addScreen(m)
    if (data.links?.[name]) easyPick(m)
    const size = new THREE.Box3().setFromObject(m).getSize(new THREE.Vector3()).multiplyScalar(1000)
    const key = keys.filter(k => name.startsWith(k)).sort((a, b) => b.length - a.length)[0]   // most specific
    const [label, spec] = specs[key] ?? [name, '']
    const side = name.endsWith('_l') ? ' (left)' : name.endsWith('_r') ? ' (right)' : ''
    const pos = name.includes('caster_front') ? ', front' : name.includes('caster_back') ? ', back' : ''
    m.userData.info = { label: label + pos + side, spec: toCm(spec), size: { x: size.x, y: size.y, z: size.z },
      stress: stressFor(data.stress, name) } satisfies PartInfo
    if (name !== 'bolts' && !label.includes('(mock)')) {
      const row = counts.get(label) ?? { label, qty: 0, spec, extra: name === 'cable_ties' || name === 'cable_straps' || /^(acc|desk)_(lan|hdmi|power|usb|aux|straps)/.test(name), names: [] }
      row.names!.push(name)
      row.qty += data.qty?.[name] ?? 1
      counts.set(label, row)
    }
  })

  // details in another colour are part of their device: they move, hide and get picked with it
  for (const [device, details] of Object.entries({ van_mirror: ['van_mirror_light', 'van_mirror_glass'], van_drawer: ['van_drawer_runners', 'van_makeup'], van_things: ['van_things_brushes'], van_stool: ['van_stool_seat'], dry_shirts: ['dry_shirts_sage', 'dry_shirts_clay', 'dry_hangers'], rack_mirror: ['rack_mirror_glass', 'rack_mirror_pads'], rack_drawer: ['rack_drawer_runners', 'rack_underwear', 'rack_underwear_grey', 'rack_underwear_black'], rack_shoes: ['rack_shoes_brown', 'rack_shoes_black'], rack_gym: ['rack_gym_dark', 'rack_gym_shorts', 'rack_gym_hangers', 'rack_gym_shorts_hangers'], rack_work: ['rack_work_undershirts', 'rack_work_trousers', 'rack_work_hangers', 'rack_work_trouser_hangers'], rack_shirts: ['rack_shirts_blue', 'rack_shirts_navy', 'rack_shirts_grey', 'rack_shirts_hangers'], rack_trousers: ['rack_trousers_navy', 'rack_trousers_black', 'rack_trousers_hangers'],
    monitor_l: ['monitor_l_screen'], monitor_r: ['monitor_r_screen'],
    desk_laptop: ['desk_laptop_keys', 'desk_laptop_caps', 'desk_laptop_pad', 'desk_laptop_screen'], desk_homepod: ['desk_homepod_top'], desk_ps4: ['desk_ps4_led'], desk_pad: ['desk_pad_keys'], desk_mug: ['desk_mug_coffee'], desk_remotes: ['desk_remotes_set'], desk_lightbar: ['desk_lightbar_led'], desk_iphone: ['desk_iphone_screen'], desk_note10: ['desk_note10_screen'], desk_note20: ['desk_note20_screen'], desk_pixel: ['desk_pixel_screen'], desk_watch_stand: ['desk_watch_cushions'], desk_watch: ['desk_watch_bezel', 'desk_watch_screen', 'desk_watch_strap'], desk_watch_2: ['desk_watch_2_dial', 'desk_watch_2_strap'], desk_watch_3: ['desk_watch_3_dial', 'desk_watch_3_strap'], desk_tv: ['desk_tv_screen'], desk_dell: ['desk_dell_screen'], desk_touch: ['desk_touch_screen'], desk_pc: ['desk_pc_front', 'desk_pc_led'],
    desk_keyboard: ['desk_keyboard_keys'], desk_mouse: ['desk_mouse_wheel', 'desk_mouse_keys'], chair: ['chair_seat'], desk_soundbar: ['desk_soundbar_grille', 'desk_soundbar_led'], desk_sub: ['desk_sub_front', 'desk_sub_cone'], acc_strip: ['acc_sockets'], acc_macbook: ['acc_macbook_gap'], acc_iphone: ['acc_iphone_screen'], acc_magicpad: ['acc_magicpad_screen'],
    acc_note10: ['acc_note10_screen'], acc_note20: ['acc_note20_screen'], acc_pixel: ['acc_pixel_screen'], console: ['console_core', 'console_glow'],
    acc_pc: ['acc_pc_fans', 'acc_pc_rgb'], acc_soundbar: ['acc_soundbar_ends', 'acc_soundbar_led'] })) {
    for (const n of details) {
      const d = root.getObjectByName(n)
      if (d) { root.getObjectByName(device)!.attach(d); d.raycast = () => {} }
    }
  }

  // the moving parts of a monitor arm hide, light up and get picked as the arm
  for (const { arm } of Object.values(data.arms ?? {})) for (const k of ['_low', '_high', '_head']) {
    const whole = root.getObjectByName(arm) as THREE.Mesh, d = root.getObjectByName(arm + k) as THREE.Mesh
    whole.attach(d); d.material = whole.material
    d.raycast = (ray, hits) => {
      const own: THREE.Intersection[] = []
      THREE.Mesh.prototype.raycast.call(d, ray, own)
      for (const h of own) hits.push({ ...h, object: whole })
    }
  }

  // a group at the pivot axis, so rotating it tilts the TV and its arms together
  let tiltGroup: THREE.Group | null = null
  const tvParts = new Set<THREE.Object3D>()
  if (data.tilt) {
    tiltGroup = new THREE.Group()
    tiltGroup.position.fromArray(data.tilt.pivot)
    root.add(tiltGroup)
    tiltGroup.updateMatrixWorld(true)
    for (const n of data.tilt.parts) {
      const o = root.getObjectByName(n)
      if (o) { tiltGroup.attach(o); tvParts.add(o) }
    }
  }

  // video screen: a plane just in front of the TV's front face, parented to the TV so it tilts and moves with it
  const tv = root.getObjectByName('tv') as THREE.Mesh | undefined
  let screen: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshBasicMaterial> | null = null
  if (tv) {
    root.updateMatrixWorld(true)
    const b = new THREE.Box3().setFromObject(tv), size = b.getSize(new THREE.Vector3()), c = b.getCenter(new THREE.Vector3())
    const bezel = 0.008
    screen = new THREE.Mesh(new THREE.PlaneGeometry(size.x - 2 * bezel, size.y - 2 * bezel),
      new THREE.MeshBasicMaterial({ color: 0x111111, toneMapped: false }))
    screen.position.set(c.x, c.y, b.max.z + 0.0008)
    screen.raycast = () => {}   // hover and clicks go to the TV behind it
    screen.userData.screen = true
    root.add(screen)
    root.updateMatrixWorld(true)
    tv.attach(screen)
  }

  // take-apart: each part's assembled position and where it goes when apart
  const mid = new THREE.Box3().setFromObject(root).getCenter(new THREE.Vector3())
  const raw: { o: THREE.Object3D; off: THREE.Vector3; stage: number }[] = []
  root.traverse(o => {
    if (!(o as THREE.Mesh).isMesh || o.name === 'floor' || o.userData.screen) return
    let off: THREE.Vector3
    if (data.explode) {
      const m = data.explode[o.name] ?? (o.name.startsWith('caster_') ? data.explode.caster : undefined)
      if (!m && o.name !== 'bolts') return
      off = m ? new THREE.Vector3(...toViewer(m)) : new THREE.Vector3()
    } else {
      off = new THREE.Box3().setFromObject(o).getCenter(new THREE.Vector3()).sub(mid).multiplyScalar(0.6)
      off.y = Math.max(off.y, 0) * 1.5
    }
    raw.push({ o, off, stage: stageOf(o.name) })
  })
  // stages -> evenly spaced ranks; each offset split into a horizontal and a vertical leg
  const ranks = [...new Set(raw.map(r => r.stage))].sort((a, b) => a - b)
  const parts: Part[] = raw.map(r => ({ o: r.o, base: r.o.position.clone(), rank: ranks.indexOf(r.stage),
    offH: new THREE.Vector3(r.off.x, 0, r.off.z), offV: new THREE.Vector3(0, r.off.y, 0),
    q0: r.o.quaternion.clone(), groundQ: r.o.quaternion.clone(), groundPos: r.o.position.clone() }))
  const casters = parts.filter(q => q.o.name.startsWith('caster'))
  casters.forEach((q, i) => {
    const pivot = new THREE.Box3().setFromObject(q.o).getCenter(new THREE.Vector3())
    q.caster = { i, pivot, sx: Math.sign(pivot.x - mid.x), sz: Math.sign(pivot.z - mid.z) }
  })
  const ground = layoutGround(parts)

  const center = new THREE.Box3().setFromObject(root).getCenter(new THREE.Vector3())
  const rows = [...counts.values()].sort((a, b) => a.label.localeCompare(b.label))
  return { root, tiltGroup, tvParts, parts, ground, stages: Math.max(1, ranks.length), center, screen, rows, tv, casterRank: casters[0]?.rank ?? -1, casters: casters.length,
    floor: root.getObjectByName('floor'), bolts: root.getObjectByName('bolts') }
}

const ease = (t: number) => (1 - Math.cos(Math.PI * t)) / 2
const clamp01 = (t: number) => Math.min(1, Math.max(0, t))
const SCREW_MAT = new THREE.MeshStandardMaterial({ color: 0x26272a, metalness: 0.6, roughness: 0.4 })   // black oxide
const SCREW_ON = new THREE.MeshStandardMaterial({ color: 0x2a5db0, metalness: 0.4, roughness: 0.4 })     // the inspected screw
const UP = new THREE.Vector3(0, 1, 0), X = new THREE.Vector3(1, 0, 0), NO_TURN = new THREE.Quaternion()

/** A socket cap screw, head up: 13 mm head, 8 mm tall, with a 6 mm hex socket; shank Ø8 × length. */
const heatMats = new Map<string, THREE.MeshStandardMaterial>()
function ScrewModel({ len, size, active = false, heat }: { len: number; size: string; active?: boolean; heat?: THREE.Color }) {
  const L = len / 1000, cap = capHead(size), hr = cap.d / 2000, hh = cap.h / 1000, sr = screwDia(size) / 2000
  let mat = active ? SCREW_ON : SCREW_MAT
  if (heat && !active) {
    const k = heat.getHexString()
    if (!heatMats.has(k)) heatMats.set(k, new THREE.MeshStandardMaterial({ color: heat, metalness: 0.1, roughness: 0.6 }))
    mat = heatMats.get(k)!
  }
  return (
    <group>
      <mesh material={mat} position={[0, L / 2 + hh / 2, 0]}>
        <cylinderGeometry args={[hr, hr, hh, 24]} />
      </mesh>
      <mesh position={[0, L / 2 + hh + 0.0001, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[cap.key / 2000 * 1.15, 6]} />
        <meshBasicMaterial color="#0b0b0c" />
      </mesh>
      <mesh material={mat}>
        <cylinderGeometry args={[sr, sr, L, 16]} />
      </mesh>
    </group>
  )
}

/** Width, depth and height lines with mm labels along the selected part's box. */
/** Detail view of a drilled part: numbered hole marks and the measurements to mark them out. */
function DrillMarks({ sheet, offset, onPick }: { sheet: Drill; offset: THREE.Vector3; onPick: (v: THREE.Vector3) => void }) {
  const at = (v: [number, number, number]) => new THREE.Vector3(...toViewer(v)).add(offset)
  return (
    <>
      {sheet.holes.map((h, i) => (
        <Html key={`h${i}`} position={at(h.pos)} center zIndexRange={[20, 0]}>
          <button type="button" className="holemark" title={`Measure from hole ${i + 1}`} aria-label={`Measure from hole ${i + 1}`}
            onClick={() => onPick(at(h.pos))}><span>{i + 1}</span></button>
        </Html>
      ))}
      {sheet.dims.map((d, i) => {
        const a = at(d.a), b = at(d.b)
        return (
          <group key={`d${i}`}>
            <Line points={[a, b]} color="#0f766e" lineWidth={2} depthTest={false} renderOrder={11} />
            <Html position={d.at ? at(d.at) : a.clone().lerp(b, 0.5)} center zIndexRange={[20, 0]} style={{ pointerEvents: 'none' }}>
              <span className="dim drilldim">{d.text}</span>
            </Html>
          </group>
        )
      })}
    </>
  )
}

/** Two picked points (holes or spots on the part): the straight distance, and how much of it is across, up and deep. */
function Measure({ pts, noDot }: { pts: THREE.Vector3[]; noDot: boolean[] }) {
  const [a, b] = pts
  const d = b ? b.clone().sub(a) : null
  const parts = d ? ([['across', d.x], ['up', d.y], ['deep', d.z]] as const).filter(([, v]) => Math.abs(v) > 0.0005) : []
  return (
    <>
      {pts.map((v, i) => !noDot[i] && (
        <Html key={i} position={v} center zIndexRange={[22, 0]} style={{ pointerEvents: 'none' }}><span className="measuredot" /></Html>
      ))}
      {d && (
        <>
          <Line points={[a, b]} color="#7c3aed" lineWidth={2.5} depthTest={false} renderOrder={12} />
          <Html position={a.clone().lerp(b, 0.5)} center zIndexRange={[21, 0]} style={{ pointerEvents: 'none' }}>
            <span className="dim measuredim">{cm(d.length() * 1000)}
              {parts.length > 1 && <small>{parts.map(([k, v]) => `${k} ${cm(Math.abs(v) * 1000)}`).join(' · ')}</small>}
            </span>
          </Html>
        </>
      )}
    </>
  )
}

function Dimensions({ box }: { box: THREE.Box3 }) {
  const { min, max } = box, o = 0.015
  const lines: { a: [number, number, number]; b: [number, number, number]; text: string }[] = [
    { a: [min.x, min.y - o, max.z + o], b: [max.x, min.y - o, max.z + o], text: `W ${cm((max.x - min.x) * 1000)}` },
    { a: [max.x + o, min.y - o, min.z], b: [max.x + o, min.y - o, max.z], text: `D ${cm((max.z - min.z) * 1000)}` },
    { a: [max.x + o, min.y, max.z + o], b: [max.x + o, max.y, max.z + o], text: `H ${cm((max.y - min.y) * 1000)}` },
  ]
  return (
    <>
      {lines.map(l => (
        <group key={l.text}>
          <Line points={[l.a, l.b]} color="#c2410c" lineWidth={2} depthTest={false} renderOrder={10} />
          <Html position={l.a.map((v, i) => (v + l.b[i]) / 2) as [number, number, number]} center style={{ pointerEvents: 'none' }}>
            <span className="dim">{l.text}</span>
          </Html>
        </group>
      ))}
    </>
  )
}

/** the chosen frame colour and board finish on one material; orig: how the model came */
function dress(mat: THREE.MeshStandardMaterial, orig: { color: THREE.Color; metalness: number; roughness: number }, ver: string, finish: Finish, wood: Wood) {
  if (WOODED.includes(ver) && mat.name === 'walnut') { setWood(mat, wood); return }
  const f = FINISHES[finish]
  if (f.color && (mat.name === 'polished_stainless' || mat.name === 'frame_paint')) { mat.color.set(f.color); mat.metalness = f.metalness; mat.roughness = f.roughness }
  else { mat.color.copy(orig.color); mat.metalness = orig.metalness; mat.roughness = orig.roughness }
}

/** A model elsewhere in the room: only looked at, never picked or taken apart. */
export function Backdrop({ ver, file, finish, wood, cloth }: { ver: string; file: string; finish: Finish; wood: Wood; cloth?: Record<string, string> }) {
  const gltf = useGLTF(`${import.meta.env.BASE_URL}models/${file}.glb?v=${import.meta.env.VITE_BUILD}`)
  const [data, setData] = useState<ModelData | null>(null)
  useEffect(() => {
    let live = true
    fetch(`${import.meta.env.BASE_URL}models/${file}.json?v=${import.meta.env.VITE_BUILD}`).then(r => r.json()).then((d: ModelData) => { if (live) setData(d) }).catch(() => {})   // without it that end of the room just stays empty
    return () => { live = false }
  }, [file])
  const model = useMemo(() => {
    if (!data) return null
    const m = prepare(gltf.scene, data, ver === 'v23' || WOODED.includes(ver))
    if (m.floor) m.floor.visible = false
    if (m.bolts) m.bolts.visible = !data.screws?.length
    for (const n of HIDE_GROUPS.mount_std) { const o = m.root.getObjectByName(n); if (o) o.visible = false }
    return m
  }, [gltf, data, ver])
  useEffect(() => {
    model?.root.traverse(o => {
      const m = o as THREE.Mesh
      if (!m.isMesh || m.userData.screen) return
      const mat = m.material as THREE.MeshStandardMaterial
      m.userData.orig ??= { color: mat.color.clone(), metalness: mat.metalness, roughness: mat.roughness, map: mat.map }
      dress(mat, m.userData.orig, ver, finish, wood)
      if (cloth?.[m.name]) mat.color.set(cloth[m.name])
    })
  }, [model, ver, finish, wood, cloth])
  const glass = useMemo(() => model?.root.getObjectByName('rack_mirror_glass') as THREE.Mesh | undefined, [model])
  return model && <>{glass && <MirrorGlass glass={glass} />}<primitive object={model.root} /></>
}

export function Stand(p: Props) {
  const { ver, data, apart, animOn, tilt, selected, activeScrew, focus, showScrews, isolated } = p
  const gltf = useGLTF(`${import.meta.env.BASE_URL}models/${p.file}.glb?v=${import.meta.env.VITE_BUILD}`)   // new build, fresh model (not the cached one)
  const model = useMemo(() => prepare(gltf.scene, data, ver === 'v23' || WOODED.includes(ver)), [gltf, data, ver])
  const camera = useThree(s => s.camera)
  const controls = useThree(s => s.controls) as OrbitControlsImpl | null
  const hovered = useRef<THREE.Mesh | null>(null)
  const ex = useRef({ v: 0, k: 0 })
  const armsHoming = useRef<Glide & { t: number; light: () => void } | null>(null)   // the monitors swinging back into place
  const fly = useRef<{ target: THREE.Vector3; pos: THREE.Vector3 } | null>(null)
  const home = useRef<{ target: THREE.Vector3; pos: THREE.Vector3 } | null>(null)
  // the hanger lock knobs come last in the list, so dropping them for the standard mount keeps every other screw's number
  const screws = useMemo(() => (data.screws ?? []).filter(s => !(p.mount === 'standard' && s.clamps.some(c => c.startsWith('hanger_')))), [data, p.mount])
  const lay = useMemo(() => lineup(screws), [screws])
  const hasScrews = screws.length > 0
  // each screw: head centre and the direction it backs out, in viewer space; its lineup spot
  const screwGeo = useMemo(() => screws.map((s, i) => ({
    head: new THREE.Vector3(...toViewer(s.pos)),
    axis: new THREE.Vector3(s.axis[0], s.axis[2], -s.axis[1]).normalize(),
    L: screwLength(s.size) / 1000,
    hh: capHead(s.size).h / 1000,
    spot: new THREE.Vector3(...lay.pos[i]),
  })), [screws, lay])
  const screwRefs = useRef<(THREE.Group | null)[]>([])

  // Assembly timeline, in build order: for each stage its parts go on, then the screws that close that
  // stage go in, before the next stage starts. A screw belongs to the last-built part it clamps; the tilt
  // screws wait for the TV (they go in once it's hung). Taking apart plays this backwards.
  const timeline = useMemo(() => {
    const rankOf = new Map(model.parts.map(q => [q.o.name, q.rank]))
    const tvRank = rankOf.get('tv') ?? 0
    const screwRank = screws.map(sc => {
      const r = Math.max(0, ...sc.clamps.map(c => rankOf.get(c) ?? 0))
      return sc.clamps.some(c => c.startsWith('tv_arm')) ? Math.max(r, tvRank) : r
    })
    const SCREW = 1.6
    const move = Array.from({ length: model.stages }, (_, k) => k === model.casterRank ? CASTER_MOVE : 1)   // rolling needs longer
    const moveAt: number[] = [], screwAt: number[] = []
    let t = 0
    for (let k = 0; k < model.stages; k++) {
      moveAt[k] = t; t += move[k]
      screwAt[k] = t; if (screwRank.includes(k)) t += SCREW
    }
    // each screw's place in its stage's screwing turn, so they go in one after another
    const order = screwRank.map((r, i) => screwRank.slice(0, i).filter(x => x === r).length)
    const count = screwRank.map(r => screwRank.filter(x => x === r).length)
    return { moveAt, screwAt, screwRank, order, count, total: t, move, SCREW }
  }, [model, screws])

  // stress heatmap: parts with a stress estimate take its colour, everything else goes plain grey
  useEffect(() => {
    model.root.traverse(o => {
      const m = o as THREE.Mesh
      if (!m.isMesh || m.userData.name === 'floor') return
      if (m.userData.screen) { if (p.heat) m.visible = false; return }   // otherwise the hide animation sets it each frame
      const mat = m.material as THREE.MeshStandardMaterial
      if (!m.userData.orig) m.userData.orig = { color: mat.color.clone(), metalness: mat.metalness, roughness: mat.roughness, map: mat.map }
      const orig = m.userData.orig, st = (m.userData.info as PartInfo | undefined)?.stress
      const map = p.heat ? null : orig.map   // the grain would muddy the heat colours
      if (mat.map !== map) { mat.map = map; mat.needsUpdate = true }
      if (!p.heat) { dress(mat, orig, ver, p.finish, p.wood); return }
      mat.color.copy(st ? heatColor(st.util) : new THREE.Color('#c9cdd2'))
      mat.metalness = 0.05; mat.roughness = 0.65
    })
  }, [model, p.heat, p.finish, p.wood, isolated])

  useEffect(() => { p.onParts(model.rows) }, [model])   // eslint-disable-line react-hooks/exhaustive-deps

  const side = ['stand', 'makeup'].includes(spotOf(ver)) && p.room ? -1 : 1   // in the room the desk stands on the stand's left, and a clothes rack in front of the makeup table's left, so look from the right
  const far = ver === DESK ? 1.35 : ['rack', 'dry'].includes(spotOf(ver)) ? 1.2 : 1   // the desk room is wider and, with the wall TV, taller than a stand; the racks are taller too
  // frame the stand once per model; another layout of the same desk keeps the view, and the seat if you were sitting
  const framed = useRef(false), apartNow = useRef(apart)
  apartNow.current = apart
  useEffect(() => {
    if (!controls) return
    framed.current = true
    const last = kept; kept = null
    if (last?.ver === ver) {
      seat.current = last.seat; fly.current = last.fly
      if (last.seat) { const c = camera as THREE.PerspectiveCamera; c.fov = last.seat.fov; c.updateProjectionMatrix() }
      return
    }
    const c = model.center, k = far * fitK(camera)
    const at = { target: c.clone(), pos: new THREE.Vector3(c.x - (ver === DESK ? 1.1 : 1.6) * side * k, c.y + 0.9 * k, c.z + 2.4 * k) }   // at the desk: just inside the left wall
    ex.current = { v: 0, k: 0 }
    if (last && p.room && spotOf(last.ver) !== spotOf(ver)) { fly.current = at; return }   // from another place in the room
    controls.target.copy(at.target); camera.position.copy(at.pos)
    controls.update()
  }, [model, controls, camera])

  // video on the TV screen; plays only while animations are on
  const video = useMemo(() => {
    const v = document.createElement('video')
    Object.assign(v, { muted: true, loop: true, playsInline: true, crossOrigin: 'anonymous' })
    return v
  }, [])
  useEffect(() => {   // set here, not above: React's dev mode runs the cleanup once and then this again
    video.src = `${import.meta.env.BASE_URL}media/screen.mp4`
    return () => { video.pause(); video.removeAttribute('src'); video.load() }
  }, [video])
  useEffect(() => {
    if (!model.screen) return
    const tex = new THREE.VideoTexture(video)
    tex.colorSpace = THREE.SRGBColorSpace
    model.screen.material.map = tex
    model.screen.material.color.set(0xffffff)
    model.screen.material.needsUpdate = true
    return () => { tex.dispose() }
  }, [model, video])
  useEffect(() => {
    if (animOn) video.play().catch(() => {})   // autoplay can be refused; the screen then shows the first frame
    else video.pause()
  }, [animOn, video])

  // taking apart or putting together cancels any close-up return trip (the explode moves the camera itself)
  const wasApart = useRef(apart)
  useEffect(() => {
    if (wasApart.current === apart) return   // just arrived: the camera may be flying over from the other end of the room
    wasApart.current = apart
    home.current = null; fly.current = null
    if (apart && seat.current && controls) { controls.target.copy(seat.current.target); camera.position.copy(seat.current.pos); seat.current = null }   // stand up first
  }, [apart])   // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => () => {   // leaving the room: hand the camera back as it was
    if (framed.current) {
      const at = home.current   // step back from a close-up
      if (at && controls) { controls.target.copy(at.target); camera.position.copy(at.pos) }
      kept = apartNow.current ? null : { ver, seat: seat.current, fly: at ? null : fly.current }
    }
    if (controls) Object.assign(controls, { enableZoom: true, enablePan: true, rotateSpeed: 1 })
    const c = camera as THREE.PerspectiveCamera; c.fov = FOV; c.updateProjectionMatrix()
  }, [controls, camera])

  const seat = useRef<Seat | null>(null)   // set while sitting in the chair, lying in bed or walking
  const copyPose = (a: { target: THREE.Vector3; pos: THREE.Vector3 }) => ({ target: a.target.clone(), pos: a.pos.clone() })
  // zoom buttons and preset angles: about the current target, flown smoothly like every other camera move
  useEffect(() => {
    if (!p.cam || !controls) return
    const { cmd } = p.cam
    let at = fly.current ?? { target: controls.target, pos: camera.position }
    if (cmd === 'sit' || cmd === 'bed' || cmd === 'walk') {
      seat.current ??= { ...copyPose(home.current ?? at), fov: SEAT_FOV }   // where to go back to on standing up
      seat.current.fov = SEAT_FOV; seat.current.inRoom = cmd !== 'sit'; home.current = null
      // the point to turn round sits just in front of the eyes, so dragging looks around instead of circling the desk
      fly.current = p.cam.at ? copyPose(p.cam.at) : { target: EYE.clone().add(GAZE.clone().sub(EYE).setLength(0.1)), pos: EYE.clone() }
      return
    }
    if (seat.current && !focus) {
      if (cmd === 'in' || cmd === 'out') { seat.current.fov = THREE.MathUtils.clamp(seat.current.fov * (cmd === 'in' ? 0.8 : 1.25), 22, 85); return }
      at = seat.current; seat.current = null
    }
    const t = at.target.clone(), off = at.pos.clone().sub(t)
    if (cmd === 'in' || cmd === 'out') off.multiplyScalar(cmd === 'in' ? 0.7 : 1 / 0.7)
    else off.copy(new THREE.Vector3(...VIEWS[cmd].dir).multiply(new THREE.Vector3(side, 1, 1)).normalize().multiplyScalar(off.length()))
    fly.current = { target: t, pos: t.clone().add(off) }
  }, [p.cam])   // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {   // the bed goes with the room: get up
    if (p.room || !seat.current?.inRoom) return
    if (home.current) home.current = copyPose(seat.current); else fly.current = copyPose(seat.current)
    seat.current = null
  }, [p.room])

  // list view: the normal take-apart plays first, then the parts lay themselves out on the floor (gr 0 -> 1)
  // and the camera flies up over them. Putting together runs it backwards.
  const listOn = apart && p.view === 'list'
  const gr = useRef({ v: 0 })
  const tmpV = useMemo(() => new THREE.Vector3(), [])
  const wasList = useRef(false)
  useEffect(() => {
    if (controls && !listOn && wasList.current) {   // leaving the floor: back to the usual view
      const c = model.center, s = far * 1.45 * fitK(camera)   // still apart here; closing up brings the camera in by the same 1.45
      fly.current = { target: c.clone(), pos: new THREE.Vector3(c.x - 1.6 * side * s, c.y + 0.9 * s, c.z + 2.4 * s) }
    }
    wasList.current = listOn
  }, [listOn, apart, controls, model])

  // the moment the user grabs the view, stop any camera fly, or it would fight the drag
  useEffect(() => {
    if (!controls) return
    const stop = () => { fly.current = null }
    controls.addEventListener('start', stop)
    return () => controls.removeEventListener('start', stop)
  }, [controls])

  // close-up: fly to the focus, keeping the current viewing direction; fly back home when it clears
  useEffect(() => {
    if (!controls) return
    if (focus) {
      if (!home.current) home.current = { target: controls.target.clone(), pos: camera.position.clone() }
      const c = new THREE.Vector3(...focus.center)
      const dir = camera.position.clone().sub(controls.target).normalize()
      fly.current = { target: c, pos: c.clone().addScaledVector(dir, Math.max(focus.radius * 3.4, 0.18) * fitK(camera)) }
    } else if (home.current) {
      fly.current = home.current
      home.current = null
    }
  }, [focus, controls, camera])

  // a cable stays in place with what it joins, so its route shows; name tags sit on each end
  const cable = !isolated && !apart && selected ? data.links?.[selected.userData.name as string] : undefined
  const ends = useMemo(() => cable && selected ? cable.map(n => {
    const o = model.root.getObjectByName(n)
    if (o) { const b = new THREE.Box3().setFromObject(o); return { n, text: (o.userData.info as PartInfo).label, at: b.getCenter(new THREE.Vector3()).setY(b.max.y + 0.03) } }
    const b = new THREE.Box3().setFromObject(selected), g = selected.geometry.attributes.position, v = new THREE.Vector3(), low = new THREE.Vector3(0, Infinity, 0)   // a socket low on the wall: the cable's lowest point
    for (let i = 0; i < g.count; i++) if (v.fromBufferAttribute(g, i).applyMatrix4(selected.matrixWorld).y < low.y) low.copy(v)
    return { n, text: n, at: low.setY(b.min.y + 0.12) }
  }) : [], [cable, selected, model])

  // fade everything except what's being inspected: the part, or the parts a screw clamps (and the screws)
  useEffect(() => {
    const keep = new Set<string>()
    if (activeScrew !== null && screws[activeScrew]) { screws[activeScrew].clamps.forEach(n => keep.add(n)); keep.add('bolts') }
    else if (selected) { keep.add(selected.userData.name); if (cable) cable.forEach(n => keep.add(n)) }
    model.root.traverse(o => {
      const m = o as THREE.Mesh
      if (!m.isMesh || m.userData.name === 'floor') return
      const name = m.userData.screen ? 'tv' : m.userData.name
      const faded = keep.size > 0 && !keep.has(name) && !(cable && keep.has(m.parent?.userData.name))   // a device keeps its details
      const mat = m.material as THREE.MeshStandardMaterial
      if (mat.transparent !== faded) mat.needsUpdate = true   // switching transparency needs a new shader
      mat.transparent = faded
      mat.opacity = faded ? cable ? 0.06 : 0.12 : 1
      mat.depthWrite = !faded
    })
  }, [model, selected, activeScrew, screws, cable])

  // hide switches: each group lifts up off the stand and fades out (0 shown .. 1 hidden)
  const hideMeshes = useMemo(() => {
    const by = Object.fromEntries(Object.keys(HIDE_GROUPS).map(g => [g, []])) as unknown as Record<HideGroup, THREE.Mesh[]>
    model.root.traverse(o => {
      const m = o as THREE.Mesh
      if (!m.isMesh) return
      const name = m.userData.screen ? 'tv' : m.userData.name
      for (const g of Object.keys(HIDE_GROUPS) as HideGroup[]) if (HIDE_GROUPS[g].includes(name)) by[g].push(m)
    })
    return { by, all: new Set(Object.values(by).flat()) }
  }, [model])
  const HEIGHT_MOVERS = ['tv', 'hanger_l', 'hanger_r', 'vesa_knobs', 'lock_knobs', 'crossbar', 'lower_rail', 'pc_shelf', 'itx_pc', 'std_plate', 'std_bolts', 'std_arms', 'std_tv_bolts']
  const heightMeshes = useMemo(() => model.parts.map(q => q.o).filter(o => HEIGHT_MOVERS.includes(o.name)), [model])   // eslint-disable-line react-hooks/exhaustive-deps
  const heightNow = useRef({ v: p.dz / 1000 })
  const drawerNow = useRef({ v: 0 })
  const glass = useMemo(() => model.root.getObjectByName('rack_mirror_glass') as THREE.Mesh | undefined, [model])
  const rightAt = useRef<[number, number] | null>(null)   // where the right button went down
  const tagRefs = useRef<(HTMLSpanElement | null)[]>([])
  const hideAnim = useRef(Object.fromEntries(Object.keys(HIDE_GROUPS).map(g => [g, p.hidden.includes(g as HideGroup) ? 1 : 0])) as Record<HideGroup, number>)   // start as asked: no fade on load

  // detail view: only the isolated part is shown
  useEffect(() => {
    model.root.traverse(o => {
      const m = o as THREE.Mesh
      if (!m.isMesh) return
      const name = m.userData.screen ? 'tv' : m.userData.name
      if (isolated) m.visible = m === isolated || m.parent === isolated && !m.userData.screen || (!!m.userData.screen && isolated.userData.name === 'tv')
      else if (hideMeshes.all.has(m)) return   // the hide animation sets these each frame
      else m.visible = name === 'bolts' ? !hasScrews && ex.current.v < 0.02 : name === 'floor' ? false : name === 'tv' && m.userData.screen ? !p.heat : true
    })
  }, [model, isolated, hasScrews, p.room, hideMeshes])   // eslint-disable-line react-hooks/exhaustive-deps


  /** how far the frame is lifted off its casters at timeline position x */
  const liftAt = (x: number) => model.casterRank < 0 ? 0
    : casterLift(1 - clamp01((x - timeline.moveAt[model.casterRank]) / timeline.move[model.casterRank]))

  useFrame((_, dt) => {
    const back = armsHoming.current
    if (back) {
      back.t = animOn ? Math.min(1, back.t + Math.min(dt, 0.05) / back.secs) : 1
      back.play(back.t); back.light()
      if (back.t === 1) armsHoming.current = null
    }
    if (model.tiltGroup) model.tiltGroup.rotation.x = THREE.MathUtils.degToRad(tilt)

    const sitting = !!seat.current && !focus, cam = camera as THREE.PerspectiveCamera, fov = sitting ? seat.current!.fov : FOV
    if (cam.fov !== fov) {
      cam.fov = animOn && Math.abs(cam.fov - fov) > 0.05 ? THREE.MathUtils.damp(cam.fov, fov, 6, dt) : fov
      cam.updateProjectionMatrix()
    }
    if (controls) { controls.enableZoom = controls.enablePan = !sitting; controls.rotateSpeed = sitting ? -0.35 : 1 }   // seated, a drag turns the head
    const f = fly.current
    if (f && controls) {
      const k = animOn ? 1 - Math.exp(-dt * 6) : 1
      controls.target.lerp(f.target, k)
      camera.position.lerp(f.pos, k)
      if (camera.position.distanceTo(f.pos) < 0.001) fly.current = null
    }

    // e.v: 0 together .. 1 apart. x walks the assembly timeline (0 = nothing built .. total = all built).
    // Each part lines up over its joint (horizontal leg), then slides straight in (vertical leg).
    const g = gr.current, gTarget = listOn && ex.current.v === 1 ? 1 : 0
    const e = ex.current, target = back ? e.v : apart || g.v > 0 ? 1 : 0, T = timeline   // off the floor first, then together
    if (gTarget === 1 && g.v === 0 && controls) {      // starting to lay out: fly up over the floor
      const c = model.ground.center, S = model.ground.size * fitK(camera)
      fly.current = { target: c.clone(), pos: c.clone().add(new THREE.Vector3(0, 1.8 * S, 0.8 * S)) }
    }
    if (e.v !== target || g.v !== gTarget) {
      const step = Math.min(dt, 0.1) / (0.55 * T.total)
      e.v = animOn ? (target > e.v ? Math.min(target, e.v + step) : Math.max(target, e.v - step)) : target
      const gs = Math.min(dt, 0.1) / 2.5                // the floor layout takes 2.5 s
      g.v = animOn ? (gTarget > g.v ? Math.min(1, g.v + gs) : Math.max(0, g.v - gs)) : gTarget
      const k = ease(e.v)
      // pull the camera back as the parts spread, so they stay in view
      if (controls && g.v === 0) camera.position.sub(controls.target).multiplyScalar((1 + 0.45 * k) / (1 + 0.45 * e.k)).add(controls.target)
      e.k = k
      const x = (1 - e.v) * T.total
      const up = liftAt(x)
      for (const q of model.parts) {
        const u = 1 - clamp01((x - T.moveAt[q.rank]) / T.move[q.rank])   // this part: 1 apart .. 0 in place
        if (q.caster) rollCaster(q, q.caster, u)
        else {
          q.o.quaternion.copy(q.q0)
          q.o.position.copy(q.base)
            .addScaledVector(q.offH, ease(clamp01((u - 0.5) / 0.5)))
            .addScaledVector(q.offV, ease(clamp01(u / 0.5)))
          if (q.rank <= model.casterRank) q.o.position.y += up
        }
        // then onto the floor, in build order, each lifting a little and settling flat
        const b = q.o.name === 'bolts' ? 0 : ease(clamp01(g.v * 1.6 - 0.6 * q.rank / Math.max(1, model.stages - 1)))
        if (b > 0) {
          tmpV.copy(q.o.position)
          q.o.position.lerpVectors(tmpV, q.groundPos, b)
          q.o.position.y += Math.sin(Math.PI * b) * 0.3
          q.o.quaternion.slerp(q.groundQ, b)
        }
        q.o.userData.u = b
        q.o.userData.lift = 0; q.o.userData.hz = 0; q.o.userData.out = 0   // the hide lift, height shift and drawer pull are re-added below
      }
      if (!isolated) {
        const together = e.v < 0.02   // the floor hides while apart, so the casters stay visible
        if (model.floor) model.floor.visible = false   // the room brings its own floor; without it the stand stands alone
        if (model.bolts) model.bolts.visible = together && !hasScrews
      }
    }

    model.ground.tags.forEach((t, i) => {               // every frame: a part can be switched off while laid out
      const el = tagRefs.current[i]
      if (el) el.style.opacity = t.part.o.visible && (t.part.o.userData.u ?? 0) > 0.97 ? '1' : '0'
    })

    // TV height: slide the parts that move with it
    const hz = heightNow.current, hzTarget = p.dz / 1000
    if (hz.v !== hzTarget) {
      const sp = Math.min(dt, 0.1) * 0.06                     // 6 cm a second
      hz.v = animOn ? (hzTarget > hz.v ? Math.min(hzTarget, hz.v + sp) : Math.max(hzTarget, hz.v - sp)) : hzTarget
    }
    for (const m of heightMeshes) {
      const h = hz.v * (1 - ease(m.userData.u ?? 0))           // parts on the floor don't take the height shift
      m.position.y += h - (m.userData.hz ?? 0); m.userData.hz = h
    }

    // the rack's drawer slides out to the front, and shuts before a take-apart
    const drawer = model.parts.find(q => q.o.name === 'rack_drawer')?.o, dw = drawerNow.current, dwTarget = p.drawerOpen && !apart && e.v === 0 ? 1 : 0
    if (drawer) {
      dw.v = !animOn ? dwTarget : dwTarget > dw.v ? Math.min(1, dw.v + Math.min(dt, 0.1) / 0.8) : Math.max(dwTarget, dw.v - Math.min(dt, 0.1) / 0.8)
      const out = ease(dw.v) * 0.28
      drawer.position.z += out - (drawer.userData.out ?? 0); drawer.userData.out = out
    }

    const hs = hideAnim.current
    for (const g of Object.keys(HIDE_GROUPS) as HideGroup[]) {
      const want = p.hidden.includes(g) ? 1 : 0
      if (hs[g] !== want) hs[g] = animOn ? (want > hs[g] ? Math.min(want, hs[g] + dt / 0.8) : Math.max(want, hs[g] - dt / 0.8)) : want
      const h = hs[g], lift = ease(h) * 0.45, alpha = 1 - clamp01((h - 0.3) / 0.7)
      for (const m of hideMeshes.by[g]) {
        if (!m.userData.screen) { m.position.y += lift - (m.userData.lift ?? 0); m.userData.lift = lift }   // the screen rides on the TV
        if (!isolated) m.visible = h < 1 && !(m.userData.screen && p.heat)
        const mat = m.material as THREE.MeshStandardMaterial, fading = h > 0 && h < 1
        if (fading) {
          if (!mat.transparent) { mat.transparent = true; mat.needsUpdate = true }
          mat.opacity = alpha; m.userData.hideFading = true
        } else if (m.userData.hideFading) {
          mat.transparent = false; mat.opacity = 1; mat.needsUpdate = true; m.userData.hideFading = false
        }
      }
    }

    // screws, every frame (the tilt-lock screws follow the TV's tilt). Per screw st: 0 screwed in ..
    // 0.5 backed out (spinning 4 turns along its axis) .. 1 standing in the lineup.
    if (hasScrews) {
      const x = (1 - e.v) * T.total
      const tiltRad = THREE.MathUtils.degToRad(tilt), piv = data.tilt ? new THREE.Vector3(...data.tilt.pivot) : null
      screwGeo.forEach((g, i) => {
        const obj = screwRefs.current[i]
        if (!obj) return
        const local = clamp01((x - T.screwAt[T.screwRank[i]]) / T.SCREW)
        const st = 1 - clamp01((local - (T.order[i] / T.count[i]) * 0.3) / 0.7)
        const head = g.head.clone()
        if (T.screwRank[i] <= model.casterRank) head.y += liftAt(x)   // already in the lifted frame
        if (HEIGHT_SCREWS.test(screws[i].name)) head.y += heightNow.current.v
        if (screws[i].tilt && piv) head.sub(piv).applyAxisAngle(X, tiltRad).add(piv)
        const out = ease(clamp01(st / 0.5))
        head.addScaledVector(g.axis, out * (g.L + 0.012))
        const q = new THREE.Quaternion().setFromUnitVectors(UP, g.axis)
          .multiply(new THREE.Quaternion().setFromAxisAngle(UP, out * 8 * Math.PI))
        const placed = head.addScaledVector(g.axis, -(g.L / 2 + g.hh / 2))   // model origin = shank centre
        if (st <= 0.5) { obj.position.copy(placed); obj.quaternion.copy(q) }
        else {
          const b = ease((st - 0.5) / 0.5)
          obj.position.lerpVectors(placed, g.spot, b)
          obj.position.y += Math.sin(Math.PI * b) * 0.12      // a small arc to and from the lineup
          obj.quaternion.slerpQuaternions(q, NO_TURN, b)
        }
      })
    }
  })

  // drag a monitor (or its arm) to swing it
  const { arms, home: armsBack } = useMemo(() => makeArms(model.root, data.arms), [model, data])
  const gl = useThree(s => s.gl), swinging = useRef(false), spot = useRef<THREE.SpotLight>(null)
  const armOf = (m: THREE.Mesh | null) => m && !apart && !isolated && ex.current.v === 0 && !armsHoming.current ? arms.find(a => a.monitor === m.userData.name || a.arm === m.userData.name) : undefined
  const moveLight = () => {
    const at = arms.map(a => a.light()).find(Boolean), l = spot.current
    if (!at || !l) return
    l.userData.z ??= l.position.z
    l.position.x = at.x; l.position.z = l.userData.z + at.z; l.target.position.set(at.x, 0, at.z); l.target.updateMatrixWorld()
  }
  const swing = (arm: Arm, e: ThreeEvent<PointerEvent>) => {
    const from = arm.head(), [x0, y0] = [e.nativeEvent.clientX, e.nativeEvent.clientY], id = e.nativeEvent.pointerId, cam = camera as THREE.PerspectiveCamera
    const look = cam.getWorldDirection(new THREE.Vector3()), across = new THREE.Vector3().crossVectors(look, UP).normalize(), away = new THREE.Vector3().crossVectors(UP, across)
    const size = 2 * e.distance * Math.tan(THREE.MathUtils.degToRad(cam.fov / 2)) / gl.domElement.clientHeight   // metres per pixel at the screen
    const deep = size / Math.max(0.5, -look.y)          // up the page is away from you; seen flat on, that goes twice as fast
    let moved = false
    if (controls) controls.enabled = false
    const move = (ev: PointerEvent) => {
      if (ev.pointerId !== id) return
      const dx = (ev.clientX - x0) * size, dy = (y0 - ev.clientY) * deep
      if (!moved && Math.hypot(ev.clientX - x0, ev.clientY - y0) <= 5) return   // still a click
      if (!moved) { moved = swinging.current = true; p.onHover(null); gl.domElement.style.cursor = 'grabbing' }
      arm.drag(from, across.x * dx + away.x * dy, across.z * dx + away.z * dy); moveLight()
    }
    const end = (ev?: PointerEvent) => {
      if (ev && ev.pointerId !== id) return
      for (const [n, f] of [['pointermove', move], ['pointerup', end], ['pointercancel', end]] as const) window.removeEventListener(n, f)
      if (controls) controls.enabled = true
      endSwing.current = null; swinging.current = false; gl.domElement.style.cursor = ''
      if (moved) { arm.settle(); p.onSwing(true) }
    }
    window.addEventListener('pointermove', move); window.addEventListener('pointerup', end); window.addEventListener('pointercancel', end)
    endSwing.current = end
  }
  const endSwing = useRef<(() => void) | null>(null)
  useEffect(() => () => endSwing.current?.(), [])
  // back to their places: on request, and before the desk comes apart
  useEffect(() => {
    endSwing.current?.()
    const way = armsHoming.current ? null : armsBack()     // already on their way: let them
    if (way) armsHoming.current = { ...way, t: 0, light: moveLight }
    p.onSwing(false)
  }, [arms, apart, p.armsHome])   // eslint-disable-line react-hooks/exhaustive-deps

  const highlight = (m: THREE.Mesh | null) => {
    if (hovered.current === m) return
    gl.domElement.style.cursor = armOf(m) ? 'grab' : ''
    if (hovered.current) (hovered.current.material as THREE.MeshStandardMaterial).emissive?.setHex(0x000000)
    hovered.current = m
    if (m) (m.material as THREE.MeshStandardMaterial).emissive?.setHex(0x2a5db0)
  }

  const selBox = useMemo(() => (selected ? new THREE.Box3().setFromObject(selected) : null), [selected])
  // drilling marks: in the detail view of a drilled part, placed where the part is now (apart or at another TV height)
  const drillSheet = isolated ? data.drill?.[isolated.userData.name as string] ?? null : null
  const drillOffset = useMemo(() => {
    const q = isolated && model.parts.find(q => q.o === isolated)
    return q ? isolated.position.clone().sub(q.base) : new THREE.Vector3()
  }, [isolated, model, apart, p.dz])   // eslint-disable-line react-hooks/exhaustive-deps
  // measuring in the detail view: click two holes or two spots on the part; a third click starts again
  const [meas, setMeas] = useState<THREE.Vector3[]>([])
  const [onHole, setOnHole] = useState<boolean[]>([])   // which picked points are holes: those get no dot, so the hole stays visible
  useEffect(() => { setMeas([]); setOnHole([]) }, [isolated])
  const pick = (v: THREE.Vector3, hole = false) => {
    setMeas(m => (m.length >= 2 ? [v] : [...m, v]))
    setOnHole(h => (h.length >= 2 ? [hole] : [...h, hole]))
  }
  // clicking a hole mark zooms in on it (keeping the viewing direction) and starts or ends a measurement;
  // once two points are picked, the camera backs off to frame both
  const pickHole = (v: THREE.Vector3) => {
    const pair = meas.length === 1 ? [meas[0], v] : null
    pick(v, true)
    if (!controls) return
    const dir = camera.position.clone().sub(controls.target).normalize()
    const len = pair ? pair[0].distanceTo(pair[1]) : 0
    const d = pair ? Math.max(len * 1.7, 0.15) : 0.12
    const right = new THREE.Vector3().crossVectors(camera.up, dir).normalize()
    const t = pair ? pair[0].clone().add(pair[1]).multiplyScalar(0.5).addScaledVector(right, -0.08 * d * sidePanel(camera)) : v.clone()   // clear of the detail panel
    fly.current = { target: t, pos: t.clone().addScaledVector(dir, d * fitK(camera)) }
  }
  // a drilled part's detail view looks at its front face, square on, so the marks read like a drawing
  useEffect(() => {
    if (!controls || !isolated || !drillSheet) return
    const b = new THREE.Box3().setFromObject(isolated), c = b.getCenter(new THREE.Vector3()), sz = b.getSize(new THREE.Vector3()), w = Math.max(sz.x, sz.y * 1.25)
    // aim a little left of and below the part, so it sits clear of the detail panel (left) and the action card (bottom right)
    if (drillSheet.view) {                          // a part read from the side or from above
      const v = new THREE.Vector3(...toViewer(drillSheet.view)).normalize(), r = Math.max(sz.x, sz.y, sz.z)
      const t = c.clone().add(new THREE.Vector3((v.z < -0.5 ? 0.2 : -0.2) * r * (1 - Math.abs(v.x)) * sidePanel(camera), 0, 0))   // clear of the detail panel, unless seen side-on; mirrored from behind
      fly.current = { target: t, pos: t.clone().addScaledVector(v, Math.max(r * 2.3, 0.3) * fitK(camera)) }
      return
    }
    const t = c.clone().add(new THREE.Vector3(-0.2 * w * sidePanel(camera), sz.y > sz.x ? 0.06 * w : -0.06 * w, 0))   // tall parts sit lower, clear of the top bar
    fly.current = { target: t, pos: t.clone().add(new THREE.Vector3(0.04 * w, 0.12 * w, 1).normalize().multiplyScalar(Math.max(w * 1.7, 0.3) * fitK(camera))) }
  }, [isolated, drillSheet, controls])

  // which screw markers to show: all (toggle), or the ones on the inspected part / the inspected screw
  const markerIds = apart ? [] : screws.map((_, i) => i).filter(i =>
    showScrews || i === activeScrew || (!!selected && screws[i].clamps.includes(selected.userData.name)))
  const tvRef = useMemo(() => ({ current: model.tv ?? null }), [model])
  const marker = (i: number, at: [number, number, number]) => (
    <Html key={i} position={at} center zIndexRange={[20, 0]}
      occlude={model.tv && !isolated ? [tvRef as React.RefObject<THREE.Object3D>] : undefined}>
      <button type="button" className={'pin' + (i === activeScrew ? ' on' : '')}
        aria-label={`Screw ${i + 1}: ${screws[i].name}, ${screws[i].size}`}
        onClick={() => p.onScrew(i)}>{i + 1}</button>
    </Html>
  )
  const pivot = data.tilt?.pivot ?? [0, 0, 0]
  const fixedMarkers = markerIds.filter(i => !screws[i].tilt).map(i => {
    const w = toViewer(screws[i].pos)
    return marker(i, HEIGHT_SCREWS.test(screws[i].name) ? [w[0], w[1] + p.dz / 1000, w[2]] : w)
  })
  const tiltMarkers = markerIds.filter(i => screws[i].tilt).map(i => {
    const w = toViewer(screws[i].pos)
    return marker(i, [w[0] - pivot[0], w[1] - pivot[1], w[2] - pivot[2]])   // tilt group space
  })

  return (
    <>
      {glass && <MirrorGlass glass={glass} />}
      <primitive
        object={model.root}
        onPointerMove={(e: ThreeEvent<PointerEvent>) => {
          const m = e.object as THREE.Mesh
          if (!m.visible) return            // hidden parts let the pointer through to what's behind
          if (swinging.current) return
          e.stopPropagation()
          if (!m.userData.info) return
          highlight(m)
          p.onHover({ info: m.userData.info, part: m.userData.name, x: e.nativeEvent.clientX, y: e.nativeEvent.clientY, angle: !apart && !isolated && /^(desk_)?tv$/.test(m.userData.name) ? screenAngle(m) : undefined })
        }}
        onPointerOut={(e: ThreeEvent<PointerEvent>) => {
          if (e.object !== hovered.current) return
          highlight(null)
          p.onHover(null)
        }}
        onPointerDown={(e: ThreeEvent<PointerEvent>) => {
          rightAt.current = e.button === 2 || e.ctrlKey ? [e.nativeEvent.clientX, e.nativeEvent.clientY] : null
          const m = e.object as THREE.Mesh, arm = armOf(m)
          if (arm && e.button === 0 && !rightAt.current && !endSwing.current && e.intersections.find(h => h.object.visible)?.object === m) swing(arm, e)   // not through what's in front
        }}
        onPointerUp={(e: ThreeEvent<PointerEvent>) => {
          // a right click (not a right drag, which moves the view); macOS sends contextmenu before the drag, so it can't tell them apart
          const at = rightAt.current, m = e.object as THREE.Mesh
          if (!at || !m.visible) return
          e.stopPropagation(); rightAt.current = null
          const g = ADDONS.find(([g]) => HIDE_GROUPS[g].includes(m.userData.name))?.[0]
          if (g && !isolated && !apart && Math.hypot(e.nativeEvent.clientX - at[0], e.nativeEvent.clientY - at[1]) <= 5) { highlight(null); p.onHover(null); p.onRemove(g) }
        }}
        onClick={(e: ThreeEvent<MouseEvent>) => {
          // a click (not a drag): the TV opens the angle panel, any other part is shown on its own to inspect
          const m = e.object as THREE.Mesh
          if (!m.visible) return            // hidden parts let the click through
          e.stopPropagation()
          if (e.delta > 5) return
          if (!m.userData.info) return
          if (isolated && m === isolated) pick(e.point.clone())   // detail view: clicks measure
          else if (m.userData.name === 'tv' && data.tilt) p.onTvClick()
          else p.onIsolate(m)
        }}
      />
      {!drillSheet && fixedMarkers}
      {model.tiltGroup && tiltMarkers.length > 0 && createPortal(<>{tiltMarkers}</>, model.tiltGroup)}
      {selBox && !drillSheet && !cable && <Dimensions box={selBox} />}
      {drillSheet && <DrillMarks sheet={drillSheet} offset={drillOffset} onPick={pickHole} />}
      {isolated && meas.length > 0 && <Measure pts={meas} noDot={onHole} />}

      {screws.map((s, i) => (
        <group key={i} ref={el => { screwRefs.current[i] = el }} visible={!isolated}
          onPointerMove={e => {
            e.stopPropagation()
            p.onHover({ info: { label: `${s.size} socket cap screw`, spec: toCm(`${s.name}. ${s.job}`),
              size: { x: 13, y: screwLength(s.size) + 8, z: 13 }, stress: screwStress(data.stress, s.name) }, x: e.nativeEvent.clientX, y: e.nativeEvent.clientY })
          }}
          onPointerOut={() => p.onHover(null)}
          onClick={e => { e.stopPropagation(); if (e.delta <= 5) p.onScrew(i) }}>
          <ScrewModel len={screwLength(s.size)} size={s.size} active={i === activeScrew}
            heat={p.heat ? heatColor(screwStress(data.stress, s.name)?.util ?? 0) : undefined} />
        </group>
      ))}
      {ver === 'v25' && <RgbGlow leds={['acc_led', 'acc_pc_rgb', 'acc_glow_lower', 'acc_glow_upper'].map(n => model.root.getObjectByName(n) as THREE.Mesh)} animOn={animOn}
        on={p.room && !apart && !isolated && !p.heat && !p.hidden.includes('acc_light')}
        shelfOn={!apart && !isolated && !p.heat && !p.hidden.includes('acc_glow')} tint={!p.heat} />}
      {ver === 'd1' && <RgbGlow leds={[model.root.getObjectByName('desk_tv_led') as THREE.Mesh]} at={[1.595, -0.334]} animOn={animOn}
        on={p.room && !apart && !isolated && !p.hidden.includes('acc_walllight')} shelfOn={false} tint />}
      {/* the light bar's pool of light on the desk; it aims at the floor below, so the screens stay clear */}
      {ver === 'd1' && <spotLight ref={spot} position={[0, 1.19, /gaming|work/.test(p.file) ? -0.032 : -0.09]} angle={0.95} penumbra={1} distance={1.1} color="#ffe2b8" intensity={p.room && !apart && !isolated && !p.hidden.includes('acc_lightbar') ? 1.3 : 0} />}
      {ends.map(e => (
        <Html key={e.n} position={e.at} center zIndexRange={[12, 0]} style={{ pointerEvents: 'none' }}><span className="lineup">{e.text}</span></Html>
      ))}
      {listOn && !isolated && model.ground.tags.map((t, i) => (
        <Html key={t.part.o.uuid} position={t.at} center zIndexRange={[12, 0]} style={{ pointerEvents: 'none' }}>
          <span ref={el => { tagRefs.current[i] = el }} className="groundtag" style={{ opacity: 0 }}>
            <b>{t.step}</b>{t.part.caster ? `${(t.part.o.userData.info as PartInfo).label.split(",")[0]} × ${model.casters}` : (t.part.o.userData.info as PartInfo | undefined)?.label ?? t.part.o.name}
          </span>
        </Html>
      ))}
      {apart && !isolated && !listOn && lay.labels.map(l => (
        <Html key={l.text} position={l.at} center zIndexRange={[10, 0]} style={{ pointerEvents: 'none' }}>
          <span className="lineup">{l.text}</span>
        </Html>
      ))}
    </>
  )
}
