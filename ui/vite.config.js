import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // Derlenen dosyalar pencerede dosya yolundan açıldığı için göreli yollar gerekir.
  base: './',
})
