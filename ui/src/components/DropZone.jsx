import { CloudArrowUp } from '@phosphor-icons/react'

const SUPPORTED = ['PDF', 'JSON', 'CSV', 'XML', 'HTML', 'JPG', 'PNG', 'WEBP', 'HEIC', 'ICO']

export default function DropZone() {
  return (
    <section className="dropzone" aria-label="Dosya ekleme alanı">
      <CloudArrowUp className="dropzone-icon" size={40} aria-hidden="true" />
      <p className="dropzone-title">Dosyaları buraya sürükleyip bırakın</p>
      <ul className="format-tags" aria-label="Desteklenen dosya türleri">
        {SUPPORTED.map((format) => (
          <li key={format}>{format}</li>
        ))}
      </ul>
      <p className="hint">veya</p>
      <button type="button" className="button-secondary">Dosya seç</button>
    </section>
  )
}
