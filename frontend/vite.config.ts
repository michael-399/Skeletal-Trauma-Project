import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// In dev, forward API calls to the FastAPI backend so the browser
// only ever talks to one origin (same as nginx does in Docker).
const apiTarget = process.env.VITE_API_PROXY_TARGET ?? 'http://localhost:5000'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': apiTarget,
      '/health': apiTarget,
    },
  },
})
