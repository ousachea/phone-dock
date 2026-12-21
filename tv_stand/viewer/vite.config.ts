import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// one id per build: written to dist/version.json and baked into the app, which reloads itself when they differ
const build = Date.now().toString(36)

// base './' so the built dist/ works from any folder or static host
export default defineConfig({
  plugins: [react(), {
    name: 'version-file',
    apply: 'build',
    generateBundle() { this.emitFile({ type: 'asset', fileName: 'version.json', source: JSON.stringify({ build }) }) },
  }],
  base: './',
  define: { 'import.meta.env.VITE_BUILD': JSON.stringify(build) },
})
