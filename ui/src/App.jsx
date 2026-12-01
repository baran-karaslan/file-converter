import { DownloadSimple } from '@phosphor-icons/react'
import { useCallback, useEffect, useRef, useState } from 'react'
import { pythonApi } from './bridge.js'
import DropZone from './components/DropZone.jsx'
import FileCard from './components/FileCard.jsx'
import TopBar from './components/TopBar.jsx'
import { STRINGS } from './i18n.js'

const MERGEABLE = ['jpg', 'png', 'webp', 'heic']
const MERGE_TARGETS = ['pdf', 'docx']

export default function App() {
  const [settings, setSettings] = useState({ language: 'tr', theme: 'dark' })
  const [files, setFiles] = useState([])
  const [targets, setTargets] = useState([])
  const [target, setTarget] = useState(null)
  const [dragging, setDragging] = useState(false)
  const [message, setMessage] = useState(null)
  const [busy, setBusy] = useState(false)
  const [merge, setMerge] = useState(false)
  const [progress, setProgress] = useState(null)
  const t = STRINGS[settings.language]

  // Kayıtlı dil ve temayı yükle.
  useEffect(() => {
    pythonApi().then((api) => api.get_settings()).then(setSettings)
  }, [])

  useEffect(() => {
    document.documentElement.dataset.theme = settings.theme
    document.documentElement.lang = settings.language
  }, [settings])

  const updateSettings = (change) => {
    const next = { ...settings, ...change }
    setSettings(next)
    pythonApi().then((api) => api.save_settings(next))
  }

  // Yeni dosyaları ekle (aynı yol iki kez eklenmez), reddedilenleri bildir.
  const addFiles = useCallback(({ files: added, rejected }) => {
    setFiles((current) => {
      const known = new Set(current.map((f) => f.path))
      return [...current, ...added.filter((f) => !known.has(f.path))]
    })
    setMessage(rejected.length ? { key: 'rejected', value: rejected.join(', ') } : null)
  }, [])

  // Python'daki drop dinleyicisi bırakılan dosyaları bu olayla gönderir.
  useEffect(() => {
    const onFiles = (event) => {
      setDragging(false)
      addFiles(event.detail)
    }
    window.addEventListener('pywebview-files', onFiles)
    return () => window.removeEventListener('pywebview-files', onFiles)
  }, [addFiles])

  // Python her dosyadan sonra ilerlemeyi bildirir (butondaki 3/10 sayacı).
  useEffect(() => {
    const onProgress = (event) => setProgress(event.detail)
    window.addEventListener('pywebview-progress', onProgress)
    return () => window.removeEventListener('pywebview-progress', onProgress)
  }, [])

  // Sürükleme sırasında alanı vurgula. dragenter/dragleave iç öğelerde de tetiklendiği için sayılır.
  const dragDepth = useRef(0)
  useEffect(() => {
    const enter = (e) => {
      e.preventDefault()
      dragDepth.current += 1
      setDragging(true)
    }
    const over = (e) => e.preventDefault()
    const leave = () => {
      dragDepth.current = Math.max(0, dragDepth.current - 1)
      if (dragDepth.current === 0) setDragging(false)
    }
    const drop = (e) => {
      e.preventDefault()
      dragDepth.current = 0
      setDragging(false)
    }
    // Python'un drop dinleyicisi olayın yayılmasını durdurduğu için drop'u yakalama aşamasında dinle,
    // yoksa sayaç sıfırlanmaz ve alan sonraki sürüklemede vurgulu kalır.
    window.addEventListener('dragenter', enter)
    window.addEventListener('dragover', over)
    window.addEventListener('dragleave', leave)
    window.addEventListener('drop', drop, true)
    return () => {
      window.removeEventListener('dragenter', enter)
      window.removeEventListener('dragover', over)
      window.removeEventListener('dragleave', leave)
      window.removeEventListener('drop', drop, true)
    }
  }, [])

  // Seçilen dosyaların ortak hedef formatları; seçili hedef geçersizleşirse ilkine geç.
  useEffect(() => {
    const formats = files.map((f) => f.format)
    pythonApi()
      .then((api) => api.get_targets(formats))
      .then((list) => {
        setTargets(list)
        setTarget((current) => (list.includes(current) ? current : list[0] ?? null))
      })
  }, [files])

  const browse = async () => addFiles(await (await pythonApi()).pick_files())

  const removeFile = (path) => setFiles((current) => current.filter((f) => f.path !== path))

  // Sıra birleştirmede sayfa sırasıdır; ok butonları bir dosyayı komşusuyla yer değiştirir.
  const moveFile = (index, step) =>
    setFiles((current) => {
      const next = [...current]
      ;[next[index], next[index + step]] = [next[index + step], next[index]]
      return next
    })

  const clearFiles = () => {
    setFiles([])
    setMessage(null)
  }

  const convert = async () => {
    const api = await pythonApi()
    const merging = canMerge && merge
    const place = await api.choose_save_location(files.map((f) => f.name), target, merging)
    if (!place) return
    setBusy(true)
    setProgress(null)
    setMessage(null)
    try {
      const result = await api.convert(files, target, place, merging)
      // Dönüşen dosyalar listeden çıkar; dönüşemeyenler tekrar denensin diye kalır.
      const failedNames = new Set(result.failed.map((f) => f.name))
      setFiles((current) => current.filter((f) => failedNames.has(f.name)))
      // Tek PDF'ten sayfa sayfa birden çok JPG çıktıysa seçilen ad değil, kaydedildikleri klasör gösterilir.
      const shown = files.length === 1 && result.done.length > 1 ? place.replace(/[\\/][^\\/]*$/, '') : place
      setMessage({ key: 'result', value: { ...result, place: shown } })
    } finally {
      setBusy(false)
      setProgress(null)
    }
  }

  // Mesajlar dil değişince yeniden çevrilsin diye anahtar + değer olarak saklanır.
  const messageText = (msg) => {
    if (msg.key !== 'result') return t[msg.key](msg.value)
    const { done, failed, place } = msg.value
    const lines = []
    if (done.length) lines.push(t.converted(done.length, place))
    if (failed.length) lines.push(t.failed(failed.map((f) => `${f.name} (${t.reasons[f.reason]})`).join(', ')))
    return lines.join(' · ')
  }

  const hasFiles = files.length > 0
  const canConvert = hasFiles && target !== null && !busy
  // Birleştirme: birden çok görsel (ICO hariç) ve hedef PDF ya da Word ise.
  const canMerge =
    files.length > 1 && MERGE_TARGETS.includes(target) && files.every((f) => MERGEABLE.includes(f.format))
  const busyText = progress && progress.total > 1 ? `${t.converting} ${progress.done}/${progress.total}` : t.converting

  return (
    <div className="app">
      <TopBar
        t={t}
        language={settings.language}
        theme={settings.theme}
        onLanguage={(language) => updateSettings({ language })}
        onTheme={(theme) => updateSettings({ theme })}
      />
      <main className="content">
        <h1 className="visually-hidden">Dosya Dönüştürücü</h1>
        <DropZone t={t} compact={hasFiles} dragging={dragging} onBrowse={browse} />
        {hasFiles && (
          <FileCard
            t={t}
            language={settings.language}
            files={files}
            targets={targets}
            target={target}
            onTarget={setTarget}
            onRemove={removeFile}
            onRemoveAll={clearFiles}
            onMove={moveFile}
            canMerge={canMerge}
            merge={merge}
            onMerge={setMerge}
          />
        )}
        <button type="button" className="button-primary" disabled={!canConvert} onClick={convert}>
          <DownloadSimple size={20} weight="bold" aria-hidden="true" />
          {busy ? busyText : t.convert}
        </button>
        <p className="status" role="status" aria-live="polite">
          {message ? messageText(message) : !hasFiles && t.needFiles}
        </p>
      </main>
    </div>
  )
}
