import { X } from '@phosphor-icons/react'
import { formatSize, targetLabel } from '../i18n.js'

export default function FileCard({ t, language, files, targets, target, onTarget, onRemove, onRemoveAll }) {
  return (
    <section className="card">
      <div className="card-header">
        <h2 className="section-label">{t.selected(files.length)}</h2>
        <button type="button" className="text-button" onClick={onRemoveAll}>{t.removeAll}</button>
      </div>
      <ul className="file-list">
        {files.map((file) => (
          <li key={file.path} className="file">
            <span className="file-ext" aria-hidden="true">{file.format.toUpperCase()}</span>
            <div className="file-info">
              <div className="file-name" title={file.path}>{file.name}</div>
              <div className="file-meta">{formatSize(file.size, language)}</div>
            </div>
            <button type="button" className="remove-button" aria-label={t.remove(file.name)} title={t.remove(file.name)} onClick={() => onRemove(file.path)}>
              <X size={16} weight="bold" aria-hidden="true" />
            </button>
          </li>
        ))}
      </ul>
      <h2 className="section-label">{t.target}</h2>
      {targets.length > 0 ? (
        <div className="chips" role="group" aria-label={t.target}>
          {targets.map((item) => (
            <button key={item} type="button" className="chip" aria-pressed={item === target} onClick={() => onTarget(item)}>
              {targetLabel(item)}
            </button>
          ))}
        </div>
      ) : (
        <p className="hint card-note">{t.noTarget}</p>
      )}
    </section>
  )
}
