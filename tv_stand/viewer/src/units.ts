/** Measurements are shown in centimetres. */
export function cm(mm: number) {
  const v = mm / 10
  const d = Math.abs(v) < 10 ? 2 : 1
  return `${Number(v.toFixed(d)).toLocaleString(undefined, { maximumFractionDigits: d })} cm`
}

/** Rewrite "42.4 × 2 mm", "640–720 mm" etc. in spec text as cm. Tool and screw sizes keep their mm
 *  names ("6 mm Allen key", "6 mm hex socket", "M8 × 16"), since that's how they're sold. */
export function toCm(text: string) {
  return text.replace(/((?:\d[\d,]*(?:\.\d+)?\s*[×–-]\s*)*\d[\d,]*(?:\.\d+)?)\s*mm\b(?!\s*(?:Allen|hex))/g, (_, nums: string) =>
    nums.replace(/\d[\d,]*(?:\.\d+)?/g, n => {
      const v = Number(n.replace(/,/g, '')) / 10
      return Number(v.toFixed(Math.abs(v) < 10 ? 2 : 1)).toLocaleString(undefined, { maximumFractionDigits: 2 })
    }) + ' cm')
}

// self-check
console.assert(toCm('Ø42.4 × 2 mm, 825 mm; 6 mm Allen key; M8 × 16') === 'Ø4.24 × 0.2 cm, 82.5 cm; 6 mm Allen key; M8 × 16', toCm('Ø42.4 × 2 mm, 825 mm; 6 mm Allen key; M8 × 16'))
console.assert(cm(1232) === '123.2 cm' && cm(25) === '2.5 cm' && cm(2) === '0.2 cm')
