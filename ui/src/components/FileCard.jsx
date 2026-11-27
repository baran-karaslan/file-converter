export default function FileCard({ files, targets, selectedTarget }) {
  return (
    <section className="card">
      <h2 className="section-label">Seçilen dosyalar ({files.length})</h2>
      <ul className="file-list">
        {files.map((file) => (
          <li key={file.name} className="file">
            <span className="file-ext" aria-hidden="true">{file.ext}</span>
            <div>
              <div className="file-name">{file.name}</div>
              <div className="file-meta">{file.meta}</div>
            </div>
          </li>
        ))}
      </ul>
      <h2 className="section-label">Hedef format</h2>
      <div className="chips" role="group" aria-label="Hedef format">
        {targets.map((target) => (
          <button key={target} type="button" className="chip" aria-pressed={target === selectedTarget}>
            {target}
          </button>
        ))}
      </div>
    </section>
  )
}
