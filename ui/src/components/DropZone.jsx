import { CloudArrowUp } from '@phosphor-icons/react'

const SUPPORTED = 'PDF · JSON · CSV · XML · HTML · JPG · PNG · WEBP · HEIC · ICO'

export default function DropZone() {
  return (
    <section className="dropzone" aria-label="Dosya ekleme alanı">
      <CloudArrowUp className="dropzone-icon" size={44} aria-hidden="true" />
      <p className="dropzone-title">Dosyaları buraya sürükleyip bırakın</p>
      <p className="hint">veya</p>
      <button type="button" className="button-secondary">Dosya seç</button>
      <p className="hint">{SUPPORTED}</p>
    </section>
  )
}
