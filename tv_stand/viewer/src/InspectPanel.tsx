import { useEffect, useState } from 'react'
import type { Drill, PartInfo, PartRow, Screw } from './types'
import { cm, toCm } from './units'
import { capHead } from './hardware'

interface Props {
  part: PartInfo | null
  partName: string | null
  screws: Screw[]
  activeScrew: number | null
  partLabel: (name: string) => string
  isolated: boolean
  rows: PartRow[]
  drill?: Drill | null
  onScrew: (i: number) => void
  onBack: () => void
  onClose: () => void
  onShowAll: () => void
  onIsolate: () => void
  /** cable -> what it joins */
  links: Record<string, string[]>
  /** inspect another part by name */
  onPart: (name: string) => void
}

export function InspectPanel(p: Props) {
  const [min, setMin] = useState(true)   // phones: folded to its title, so the part stays in view
  const { part, partName, screws, activeScrew, partLabel, isolated, rows, onScrew, onBack, onClose } = p
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose() }
    addEventListener('keydown', onKey)
    return () => removeEventListener('keydown', onKey)
  }, [onClose])

  const s = activeScrew !== null ? screws[activeScrew] : null
  const onPart = partName ? screws.map((x, i) => [x, i] as const).filter(([x]) => x.clamps.includes(partName)) : []
  const baseLabel = part?.label.replace(/,? ?\((left|right)\)$/, '').replace(/, (front|back)$/, '') ?? ''
  const qty = rows.find(r => r.label === baseLabel)?.qty
  const connects = [...new Set(onPart.flatMap(([x]) => x.clamps).filter(n => n !== partName))].map(partLabel)

  const ends = partName ? p.links[partName] : undefined
  const cables = partName ? Object.entries(p.links).filter(([, e]) => e.includes(partName)) : []
  const nameOf = (n: string) => n.includes(' ') ? n : partLabel(n)

  return (
    <section className={`panel inspect${min ? ' min' : ''}`} aria-labelledby="insp-h">
      <button type="button" className="close" aria-label="Close inspect" onClick={onClose}>×</button>
      <button type="button" className="fold" aria-expanded={!min} onClick={() => setMin(m => !m)}>{min ? 'More ▾' : 'Less ▴'}</button>
      {s ? (
        <>
          {part && <button type="button" className="link" onClick={onBack}>← {part.label}</button>}
          <h2 id="insp-h">Screw {activeScrew! + 1}: {s.name}</h2>
          <dl>
            <dt>Screw</dt><dd>{s.size} socket cap, stainless A2</dd>
            <dt>Head</dt><dd>Ø{capHead(s.size).d / 10} × {capHead(s.size).h / 10} cm, {capHead(s.size).key} mm hex socket ({capHead(s.size).key} mm Allen key)</dd>
            <dt>Threads into</dt><dd>{toCm(s.into)}</dd>
            <dt>Clamps</dt><dd>{s.clamps.map(partLabel).join(' + ')}</dd>
            <dt>Tighten</dt><dd>{s.torque} (a guide: check the nut maker's rating)</dd>
          </dl>
          <p className="job">{toCm(s.job)}</p>
        </>
      ) : part ? (
        <>
          {isolated && <p className="eyebrow">Detail view</p>}
          <h2 id="insp-h">{part.label}</h2>
          {isolated && <p className="measurehint">Click a hole to zoom in on it; click a second hole (or any two spots on the part) to measure between them. A third click starts again. Scroll or pinch to zoom back out.</p>}
          {ends && <>
            <h3>Connects</h3>
            <ul className="screws">{ends.map(n => <li key={n}>{n.includes(' ') ? nameOf(n) : <button type="button" className="link" onClick={() => p.onPart(n)}>{nameOf(n)}</button>}</li>)}</ul>
          </>}
          <p>{part.spec}</p>
          {cables.length > 0 && <>
            <h3>Cables</h3>
            <ul className="screws">{cables.map(([c, e]) => <li key={c}><button type="button" className="link" onClick={() => p.onPart(c)}>{partLabel(c)}</button> to {e.filter(n => n !== partName).map(nameOf).join(', ')}</li>)}</ul>
          </>}
          {!ends && <dl>
            <dt>Width</dt><dd>{cm(part.size.x)}</dd>
            <dt>Depth</dt><dd>{cm(part.size.z)}</dd>
            <dt>Height</dt><dd>{cm(part.size.y)}</dd>
            {qty !== undefined && <><dt>In this stand</dt><dd>{qty}</dd></>}
            {connects.length > 0 && <><dt>Screwed to</dt><dd>{connects.join(', ')}</dd></>}
          </dl>}
          {p.drill && (
            <>
              <h3>Drilling</h3>
              <p className="muted">{p.drill.stock}</p>
              <ol className="drill">{p.drill.steps.map(t => <li key={t}>{t}</li>)}</ol>
              <ul className="drill-holes">{p.drill.holes.map((h, i) => <li key={i}><span className="num hole">{i + 1}</span> {h.label}</li>)}</ul>
            </>
          )}
          {!ends && !cables.length && <h3>Screw points on this part</h3>}
          {ends || cables.length ? null : onPart.length ? (
            <ul className="screws">
              {onPart.map(([x, i]) => (
                <li key={i}><button type="button" className="link" onClick={() => onScrew(i)}>
                  <span className="num">{i + 1}</span> {x.name}: {x.size}
                </button></li>
              ))}
            </ul>
          ) : <p className="muted">{screws.length ? 'None: this part is held by the parts around it.' : 'Screw points are listed from v15 on.'}</p>}
          <div className="row-btns">
            {isolated
              ? <button type="button" onClick={p.onShowAll}>Show everything</button>
              : <button type="button" onClick={p.onIsolate}>See it on its own</button>}
          </div>
        </>
      ) : null}
    </section>
  )
}
