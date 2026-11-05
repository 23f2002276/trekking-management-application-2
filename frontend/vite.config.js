import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

const apiTarget = `http://127.0.0.1:${process.env.API_PORT || 5000}`

export default defineConfig({
  plugins: [vue()],
  server: {
    proxy: { '/api': apiTarget }
  },
  preview: {
    proxy: { '/api': apiTarget }
  }
})
