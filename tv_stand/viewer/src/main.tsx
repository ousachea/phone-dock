import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App'
import './styles.css'

createRoot(document.getElementById('root')!).render(<StrictMode><App /></StrictMode>)

// auto-refresh: when a newer build is published, reload to it. Checked every minute and whenever the tab comes back.
async function checkForUpdate() {
  try {
    const r = await fetch(`${import.meta.env.BASE_URL}version.json?t=${Date.now()}`, { cache: 'no-store' })
    const { build } = await r.json()
    if (build && build !== import.meta.env.VITE_BUILD) location.reload()
  } catch { /* offline, or the dev server (no version file): try again later */ }
}
setInterval(checkForUpdate, 60_000)
document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') checkForUpdate() })
