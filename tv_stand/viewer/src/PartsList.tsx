import { useState } from 'react'
import type { PartRow, Screw } from './types'
import { bySize, capHead, nutCounts } from './hardware'
import { toCm } from './units'

interface Props {
  rows: PartRow[]
  screws: Screw[]
  boltsSpec: string | null
  onScrew: (i: number) => void
  onClose: () => void
}

// rows grouped by where they go on the stand, in build order; labels not listed here go under "Other"
const GROUPS: [string, string[]][] = [
  ['Desk', ['Desk top', 'Desk leg frame', 'Desk tie bar', 'Mouse pad (whole desk)', 'Swing arm', 'Laptop arm', 'PS4 under-desk mount', 'PC under-desk mount', 'Tilting TV wall mount', 'Cable channel (wall)', 'RGB light strip (TV)', 'Cable raceway (desk back)', 'Watch stand (3D printed)', 'Phone charging station', 'USB-C charger (3 ports)', 'USB-C dock', 'Cable tray', 'Cable sleeve (desk leg)', 'Surge-protected strip (6 sockets)', 'Network switch (5 ports)', 'Controller charger', 'Remote holder', 'Coaster', 'Footrest']],
  ['Frame', ['End frame', 'Lower deck', 'Lower bar', 'Upper deck', 'Upper bar', 'Side box', 'Rubber pad', 'LED strip', 'USB socket', 'USB extension lead', 'Magnetic hook', 'Foot', 'Wood screw 4 × 50 mm', 'Wood screw 4 × 30 mm', 'Cable cover', 'Power cord', 'Power strip with USB', 'Phone charging stand', 'Charging cable', 'Tray', 'Tablet arm', 'Table top', 'Front bar', 'Back bar', 'Drawer', 'Drawer support', 'Corner bracket', 'Lighted mirror', 'Stool', 'Hanger rail', 'Rod frame', 'Low bar', 'Rail', 'Rail divider', 'Short post', 'Base frame', 'Bottom shelf', 'Shoe shelf', 'Underwear drawer', 'Drawer slide', 'Mirror', 'Top shelf', 'Caster', 'Wood screw 4 × 20 mm', 'Wood screw 4 × 12 mm', 'Front frame', 'Back frame', 'Back leg', 'Side frame', 'Flat bar (crossbar / lower rail)', 'Lower tie tube', 'Walnut foot bar', 'Back panel', 'Base shelf', 'Locking caster']],
  ['TV mount', ['Hanger', 'VESA knob screw', 'Hanger lock knob', 'Standard TV wall plate', 'Wall plate bolt', 'Standard TV arm', 'TV arm bolt', 'Mounting rail', 'TV wall plate (store-bought)', 'TV arm (store-bought)']],
  ['Console tray', ['Console tray rail', 'Console tray (walnut)', 'Tray screw', 'Cable channel', 'Channel screw']],
  ['Storage', ['Cabinet', 'Glass front', 'Power strip', 'Shelf', 'Pegboard', 'Hanging bar', 'Storage bag']],
  ['Add-ons', ['Slot-in shelf', 'Shelf bracket', 'Slot-in hook', 'Power strip (behind the panel)', 'Wood screw 4 × 16 mm', 'LED strip', 'Shelf LED strip', 'Phone stand', 'Tablet stand', 'Phone rack', 'USB-C charger (6 ports)']],
  ['PC', ['PC shelf']],
  ['Device plates', ['Device plate (power strip)', 'Device plate (modem + Wi-Fi)', 'Plate hanging screw']],
  ['Cable management (not counted)', ['White cable tie', 'Velcro cable strap', 'Ethernet cable', 'HDMI cable', 'Power cable', 'USB cable', 'USB cable (shelf lights)', 'USB-C charging cable', 'USB-C charging cable (short)', 'USB-C cable (laptop)', 'USB-C video cable (Note 10)', 'AUX cable', 'USB cable (watch charger)', 'USB cable (controller charger)']],
]

// different parts that are the same piece of stock: one line, quantities added
const SAME: Record<string, string> = { 'Crossbar': 'Flat bar (crossbar / lower rail)', 'Lower rail': 'Flat bar (crossbar / lower rail)' }

function grouped(all: PartRow[]): [string, PartRow[]][] {
  const rows: PartRow[] = []
  for (const r of all) {
    const label = SAME[r.label] ?? r.label, same = rows.find(x => x.label === label)
    if (same) same.qty += r.qty
    else rows.push({ ...r, label })
  }
  const out = GROUPS.map(([g, labels]) => [g, labels.flatMap(l => rows.filter(r => r.label === l))] as [string, PartRow[]])
  const known = new Set(GROUPS.flatMap(([, l]) => l))
  out.push(['Other', rows.filter(r => !known.has(r.label))])
  return out.filter(([, rs]) => rs.length > 0)
}

export function PartsList({ rows, screws, boltsSpec, onScrew, onClose }: Props) {
  const nuts = nutCounts(screws)
  const [min, setMin] = useState(true)   // phones: folded to its title
  const total = rows.reduce((n, r) => n + (r.extra ? 0 : r.qty), 0)
  return (
    <section className={`panel parts${min ? ' min' : ''}`} aria-labelledby="parts-h">
      <button type="button" className="close" aria-label="Close parts list" onClick={onClose}>×</button>
      <button type="button" className="fold" aria-expanded={!min} onClick={() => setMin(m => !m)}>{min ? 'More ▾' : 'Less ▴'}</button>
      <h2 id="parts-h">Parts list</h2>
      <table>
        <thead><tr><th scope="col">Part</th><th scope="col" className="qty">Qty</th></tr></thead>
        <tbody>
          {grouped(rows).map(([g, rs], _, all) => [
            all.length > 1 && <tr key={g} className="group"><th scope="rowgroup" colSpan={2}>{g}</th></tr>,
            ...rs.map(r => <tr key={r.label} title={toCm(r.spec)}><td>{r.label}</td><td className="qty">{r.qty}</td></tr>),
          ])}
        </tbody>
        <tfoot><tr><td>Parts</td><td className="qty">{total}</td></tr></tfoot>
      </table>

      <h3>Screws and nuts</h3>
      {screws.length ? (
        <table>
          <tbody>
            {bySize(screws).map(([size, ids]) => (
              <tr key={size}>
                <td>
                  <button type="button" className="link" onClick={() => onScrew(ids[0])}>{size} socket cap screw</button>
                  <div className="muted">{[...new Set(ids.map(i => screws[i].name.replace(/ \((left|right)\)$/, '')))].join(', ')}</div>
                </td>
                <td className="qty">{ids.length}</td>
              </tr>
            ))}
            {nuts.rivet > 0 && <tr><td>{nuts.rivetSize} rivet nut<div className="muted">Fitted in the tubes by the maker</div></td><td className="qty">{nuts.rivet}</td></tr>}
            {nuts.clinch > 0 && <tr><td>M8 clinch nut<div className="muted">Pressed into the plates and brackets by the maker</div></td><td className="qty">{nuts.clinch}</td></tr>}
            {[...new Set(screws.map(sc => capHead(sc.size).key))].sort((a, b) => a - b).map(k => <tr key={k}><td>{k} mm Allen key</td><td className="qty">1</td></tr>)}
          </tbody>
        </table>
      ) : <p className="muted">{boltsSpec ?? 'No screw list for this version.'}</p>}
    </section>
  )
}
