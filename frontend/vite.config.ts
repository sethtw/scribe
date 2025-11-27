import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0', // Required for Docker networking (bind to all interfaces)
    port: 5173,
    strictPort: true,
    watch: {
      usePolling: true, // Enable polling for file watching in Docker (Windows/Mac compatibility)
      interval: 1000, // Poll every 1 second
    },
  },
})
