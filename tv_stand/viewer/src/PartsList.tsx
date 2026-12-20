import type { PartRow, Screw } from './types'
import { bySize, nutCounts } from './hardware'
import { toCm } from './units'

interface Props {
  rows: PartRow[]
  screws: Screw[]
  boltsSpec: string | null
  onScrew: (i: number) => void
  onClose: () => void
}

export function PartsList({ rows, screws, boltsSpec, onScrew, onClose }: Props) {
  const nuts = nutCounts(screws)
  const total = rows.reduce((n, r) => n + r.qty, 0)
  return (
    <section className="panel parts" aria-labelledby="parts-h">
      <button type="button" className="close" aria-label="Close parts list" onClick={onClose}>×</button>
      <h2 id="parts-h">Parts list</h2>
      <table>
        <thead><tr><th scope="col">Part</th><th scope="col" className="qty">Qty</th></tr></thead>
        <tbody>
          {rows.map(r => <tr key={r.label} title={toCm(r.spec)}><td>{r.label}</td><td className="qty">{r.qty}</td></tr>)}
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
            {nuts.rivet > 0 && <tr><td>M8 rivet nut<div className="muted">Fitted in the tubes by the maker</div></td><td className="qty">{nuts.rivet}</td></tr>}
            {nuts.clinch > 0 && <tr><td>M8 clinch nut<div className="muted">Pressed into the plates and brackets by the maker</div></td><td className="qty">{nuts.clinch}</td></tr>}
            <tr><td>6 mm Allen key</td><td className="qty">1</td></tr>
          </tbody>
        </table>
      ) : <p className="muted">{boltsSpec ?? 'No screw list for this version.'}</p>}
    </section>
  )
}
