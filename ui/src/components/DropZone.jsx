import { CloudArrowUp } from '@phosphor-icons/react'

const SUPPORTED = ['PDF', 'JSON', 'CSV', 'XML', 'HTML', 'JPG', 'PNG', 'WEBP', 'HEIC', 'ICO']

// compact: dosya seçildikten sonra listeye yer açmak için küçülmüş hali.
export default function DropZone({ t, compact, dragging, onBrowse }) {
  const className = ['dropzone', compact && 'compact', dragging && 'dragging'].filter(Boolean).join(' ')

  if (compact) {
    return (
      <section className={className} aria-label={t.dropArea}>
        <CloudArrowUp className="dropzone-icon" size={34} aria-hidden="true" />
        <p className="dropzone-text">{dragging ? t.dropNow : t.dropMore}</p>
        <button type="button" className="button-secondary" onClick={onBrowse}>{t.browse}</button>
      </section>
    )
  }

  return (
    <section className={className} aria-label={t.dropArea}>
      <CloudArrowUp className="dropzone-icon" size={40} aria-hidden="true" />
      <p className="dropzone-title">{dragging ? t.dropNow : t.dropTitle}</p>
      <ul className="format-tags" aria-label={t.supported}>
        {SUPPORTED.map((format) => (
          <li key={format}>{format}</li>
        ))}
      </ul>
      <p className="hint">{t.or}</p>
      <button type="button" className="button-secondary" onClick={onBrowse}>{t.browse}</button>
    </section>
  )
}
