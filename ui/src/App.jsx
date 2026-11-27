import { DownloadSimple } from '@phosphor-icons/react'
import DropZone from './components/DropZone.jsx'
import FileCard from './components/FileCard.jsx'
import TopBar from './components/TopBar.jsx'

// Örnek veri: 3. adımda gerçek dosya seçimiyle değiştirilecek.
const DEMO_FILES = [
  { name: 'teklif-2026.pdf', ext: 'PDF', meta: '2,4 MB · 6 sayfa' },
  { name: 'sozlesme.pdf', ext: 'PDF', meta: '1,1 MB · 3 sayfa' },
]
const DEMO_TARGETS = ['Word', 'Excel', 'PowerPoint', 'JSON', 'JPG']

export default function App() {
  return (
    <div className="app">
      <TopBar />
      <main className="content">
        <h1 className="visually-hidden">File Converter</h1>
        <DropZone />
        <FileCard files={DEMO_FILES} targets={DEMO_TARGETS} selectedTarget="Word" />
        <button type="button" className="button-primary">
          <DownloadSimple size={20} weight="bold" aria-hidden="true" />
          Dönüştür ve kaydet
        </button>
      </main>
    </div>
  )
}
