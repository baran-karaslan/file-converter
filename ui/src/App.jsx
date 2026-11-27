import { useEffect, useState } from 'react'

// Geçici başlangıç ekranı. Asıl tasarım 2. adımda gelecek.
export default function App() {
  const [bridge, setBridge] = useState('bekleniyor…')

  useEffect(() => {
    // pywebview, Python köprüsü hazır olunca bu olayı yayınlar.
    const check = async () => setBridge(await window.pywebview.api.ping())
    if (window.pywebview?.api) check()
    else window.addEventListener('pywebviewready', check, { once: true })
  }, [])

  return (
    <main>
      <h1>File Converter</h1>
      <p>Python köprüsü: {bridge}</p>
    </main>
  )
}
