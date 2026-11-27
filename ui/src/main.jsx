import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
// Yazı tipleri uygulamanın içine gömülü, internet gerekmez.
import '@fontsource/inter/400.css'
import '@fontsource/inter/600.css'
import '@fontsource/inter/700.css'
import '@fontsource/outfit/600.css'
import './index.css'
import App from './App.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
