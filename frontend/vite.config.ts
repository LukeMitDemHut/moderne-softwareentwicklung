import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'
import vuetify from 'vite-plugin-vuetify'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue(),
    vuetify({ autoImport: true }),
    vueDevTools(),
  ],
  server: {
    // Relative /api calls are forwarded across the compose network to the API container.
    // allowedHosts trusts the compose service name the E2E browser arrives with.
    proxy: {
      '/api': 'http://app:8000',
    },
    allowedHosts: ['frontend'],
    // Docker on Windows does not forward file change events into the container.
    watch: {
      usePolling: true,
      interval: 500,
    },
  },
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
})
