import react from '@vitejs/plugin-react'
import { defineConfig, loadEnv } from 'vite'

// In dev, forward API calls to the FastAPI backend so the browser
// only ever talks to one origin (same as nginx does in Docker).
// The port comes from API_PORT in the project's root .env, like docker-compose.
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, '..', '')
  const apiTarget =
    process.env.VITE_API_PROXY_TARGET ?? `http://localhost:${env.API_PORT || 8000}`

  return {
    plugins: [react()],
    server: {
      port: 3000,
      proxy: {
        '/api': apiTarget,
        '/health': apiTarget,
      },
    },
  }
})
