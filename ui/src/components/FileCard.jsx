import { CaretDown, CaretUp, X } from '@phosphor-icons/react'
import { formatSize, targetLabel } from '../i18n.js'

export default function FileCard({
  t, language, files, targets, target, onTarget, onRemove, onRemoveAll, onMove, canMerge, merge, onMerge,
}) {
  const ordered = files.length > 1
  return (
    <section className="card">
      <div className="card-header">
        <h2 className="section-label">{t.selected(files.length)}</h2>
        <button type="button" className="text-button" onClick={onRemoveAll}>{t.removeAll}</button>
      </div>
      <ul className="file-list">
        {files.map((file, index) => (
          <li key={file.path} className="file">
            <span className="file-ext" aria-hidden="true">{file.format.toUpperCase()}</span>
            <div className="file-info">
              <div className="file-name" title={file.path}>{file.name}</div>
              <div className="file-meta">{formatSize(file.size, language)}</div>
            </div>
            {ordered && (
              <>
                <button type="button" className="icon-small" aria-label={t.moveUp(file.name)} title={t.moveUp(file.name)}
                  disabled={index === 0} onClick={() => onMove(index, -1)}>
                  <CaretUp size={16} weight="bold" aria-hidden="true" />
                </button>
                <button type="button" className="icon-small" aria-label={t.moveDown(file.name)} title={t.moveDown(file.name)}
                  disabled={index === files.length - 1} onClick={() => onMove(index, 1)}>
                  <CaretDown size={16} weight="bold" aria-hidden="true" />
                </button>
              </>
            )}
            <button type="button" className="icon-small" aria-label={t.remove(file.name)} title={t.remove(file.name)} onClick={() => onRemove(file.path)}>
              <X size={16} weight="bold" aria-hidden="true" />
            </button>
          </li>
        ))}
      </ul>
      <h2 className="section-label">{t.target}</h2>
      {targets.length > 0 ? (
        <div className="target-row">
          <div className="chips" role="group" aria-label={t.target}>
            {targets.map((item) => (
              <button key={item} type="button" className="chip" aria-pressed={item === target} onClick={() => onTarget(item)}>
                {targetLabel(item)}
              </button>
            ))}
          </div>
          {canMerge && (
            <label className="switch-row" title={t.mergeHint}>
              <input type="checkbox" role="switch" className="switch" checked={merge} aria-describedby="merge-hint"
                onChange={(e) => onMerge(e.target.checked)} />
              <span className="switch-label">{t.merge(targetLabel(target))}</span>
              <span id="merge-hint" className="visually-hidden">{t.mergeHint}</span>
            </label>
          )}
        </div>
      ) : (
        <p className="hint card-note">{t.noTarget}</p>
      )}
    </section>
  )
}
