export type Vec3 = [number, number, number]

/** One version's data, written by `python3 make_preview.py <ver> --data`. */
export interface ModelData {
  specs: Record<string, [label: string, spec: string]>
  tilt: { pivot: Vec3; min: number; max: number; parts: string[] } | null
  /** take-apart offsets per part, model mm (x across, y front-, z up); null = spread out from the centre */
  explode: Record<string, Vec3> | null
  /** screw points (v15 on); positions in model mm at the default height and 0° tilt */
  screws?: Screw[] | null
  /** hand-calculated stress per part (and per screw kind under _screws), v22 on */
  /** how many real pieces one model part stands for (e.g. 3 clips modelled as one mesh) */
  qty?: Record<string, number> | null
  /** cable part -> what it joins: part names, or plain words for something outside the model (the wall socket) */
  links?: Record<string, string[]> | null
  /** a screen's sockets: [name, the cable part in it, null = free, '?' = not known] */
  ports?: Record<string, [port: string, cable: string | null][]> | null
  /** the desk's monitor arms by the monitor they hold: joints in model mm, the cables strapped on, what sits on the screen */
  arms?: Record<string, ArmData> | null
  tools?: string | null
  /** TV height settings (v22 on): each has its own model file and screw positions */
  heights?: { label: string; dz: number; file: string; screws: Screw[] }[] | null
  stress?: (Record<string, Stress> & { _screws?: Record<string, Stress> }) | null
  /** drilling sheets for the drilled stock parts (v22 on), model mm at the top TV height */
  drill?: Record<string, Drill> | null
}

export interface ArmData { arm: string; post: number[]; elbow: number[]; head: number[]; z: number[]; cables: string[]; rides: string[] }

export interface Drill {
  stock: string
  steps: string[]
  holes: { pos: Vec3; axis: Vec3; d: number; label: string }[]
  dims: { a: Vec3; b: Vec3; text: string; at?: Vec3 }[]
  /** which way the camera looks from (model direction, part to camera); default: the front */
  view?: Vec3   // at: where the label goes, if not mid-line
}

export interface Screw {
  name: string
  pos: Vec3             // head centre
  axis: Vec3            // unit direction the head faces (the screw backs out along it)
  size: string          // e.g. "M8 × 90"
  into: string          // what it threads into
  clamps: string[]      // part names it holds together
  job: string
  torque: string
  tilt?: boolean        // moves with the TV when it tilts
}

export interface Focus { center: [number, number, number]; radius: number }
export interface PartRow {
  label: string; qty: number; spec: string
  /** cable ties and straps: listed, but left out of the parts count */
  extra?: boolean
  /** the model parts counted in this row */
  names?: string[]
}

export interface Stress { util: number; value: number; limit: number; unit: string; where?: string; how: string }
export interface PartInfo { label: string; spec: string; size: { x: number; y: number; z: number }; stress?: Stress }
export interface Hover { info: PartInfo; x: number; y: number; angle?: number; part?: string }

/** the desk room's model; every other one belongs to the TV room */
export const DESK = 'd1'
/** the clothes rack's model */
export const RACK = 'rack'
/** the storage box behind the head of the bed */
export const BED = 'bed'
/** the drying rack for wet laundry */
export const DRY = 'dry'
/** the makeup table under the window */
export const MAKEUP = 'makeup'
/** the places in the room, each with its own tab */
export type Spot = 'desk' | 'stand' | 'rack' | 'bed' | 'dry' | 'makeup'
export const spotOf = (ver: string): Spot => ver === DESK ? 'desk' : ver === RACK ? 'rack' : ver === BED ? 'bed' : ver === DRY ? 'dry' : ver === MAKEUP ? 'makeup' : 'stand'
/** the desk's layouts: each is its own model (d1-gaming), with its own cable runs */
export const LAYOUTS = [['', 'Today', 'The desk as it stands now'], ['mirror', 'Mirrored', 'Left and right swapped'], ['clean', 'Clean', 'PC under the desk, small things at the edges'],
  ['gaming', 'Gaming', 'One monitor straight ahead, the other turned beside it, controller in front'], ['work', 'Work', 'Middle monitor, MacBook and Dell in one row, second monitor on the left']] as const
export type Layout = typeof LAYOUTS[number][0]
/** the models that take a board finish */
export const WOODED: readonly string[] = ['v25', DESK, RACK, BED, MAKEUP]
/** the current stand styles, shown first in the menu, and the desk, the racks, the headboard shelf and the makeup table, which have their own tabs */
export const STYLES: Record<string, [short: string, full: string]> = {
  v22: ['Stainless', 'Stainless rolling stand'], v23: ['Cabinet', 'A-frame with cabinet'], v24: ['Pegboard', 'A-frame with pegboard'],
  v25: ['Wall', 'Wall stand with add-ons'],
  [DESK]: ['Desk', 'Desk setup'],
  [RACK]: ['Rack', 'Clothes rack'],
  [BED]: ['Headboard', 'Headboard shelf'],
  [DRY]: ['Laundry', 'Drying rack'],
  [MAKEUP]: ['Makeup', 'Makeup table'],
}
export const VERSIONS = ['v22', 'v23', 'v24', 'v25', 'v21', 'v20', 'v19', 'v18', 'v17', 'v16', 'v15', 'v14', 'v13', 'v12', 'v11', 'v10', 'v9', 'v8', 'v7', 'v6', 'v5'] as const

/** the version a URL hash names: a style slug (#cabinet) or a version id (#v21); the newest style otherwise */
export function verFromHash() {
  const h = decodeURIComponent(location.hash.slice(1)).toLowerCase()
  return Object.keys(STYLES).find(v => STYLES[v][0].toLowerCase() === h) ?? ((VERSIONS as readonly string[]).includes(h) ? h : VERSIONS[0])
}
