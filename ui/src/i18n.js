// Arayüzdeki tüm metinler, iki dilde. Yeni metin eklerken iki dile de eklenmeli.
export const STRINGS = {
  tr: {
    language: 'Dil',
    toLight: 'Aydınlık temaya geç',
    toDark: 'Karanlık temaya geç',
    dropArea: 'Dosya ekleme alanı',
    dropTitle: 'Dosyaları buraya sürükleyip bırakın',
    dropMore: 'Daha fazla dosya eklemek için buraya bırakın',
    dropNow: 'Bırakın, listeye ekleyelim',
    supported: 'Desteklenen dosya türleri',
    or: 'veya',
    browse: 'Dosya seç',
    selected: (n) => `Seçilen dosyalar (${n})`,
    removeAll: 'Tümünü kaldır',
    remove: (name) => `${name} dosyasını kaldır`,
    moveUp: (name) => `${name} dosyasını yukarı taşı`,
    moveDown: (name) => `${name} dosyasını aşağı taşı`,
    merge: (label) => `Tek ${label} dosyasında birleştir`,
    mergeHint: 'Görseller listedeki sırayla, her biri ayrı sayfa olur.',
    target: 'Hedef format',
    noTarget: 'Bu dosyaların ortak bir hedef formatı yok. Aynı türden dosyaları birlikte seçin.',
    convert: 'Dönüştür ve kaydet',
    converting: 'Dönüştürülüyor…',
    needFiles: 'Başlamak için dosya ekleyin.',
    rejected: (names) => `Desteklenmeyen dosyalar eklenmedi: ${names}`,
    converted: (count, place) => (count === 1 ? `Kaydedildi: ${place}` : `${count} dosya kaydedildi: ${place}`),
    failed: (list) => `Dönüştürülemedi: ${list}`,
    reasons: { not_ready: 'bu dönüşüm henüz eklenmedi', error: 'dosya okunamadı ya da bozuk' },
  },
  en: {
    language: 'Language',
    toLight: 'Switch to light theme',
    toDark: 'Switch to dark theme',
    dropArea: 'File drop area',
    dropTitle: 'Drag and drop files here',
    dropMore: 'Drop here to add more files',
    dropNow: 'Drop to add them to the list',
    supported: 'Supported file types',
    or: 'or',
    browse: 'Choose files',
    selected: (n) => `Selected files (${n})`,
    removeAll: 'Remove all',
    remove: (name) => `Remove ${name}`,
    moveUp: (name) => `Move ${name} up`,
    moveDown: (name) => `Move ${name} down`,
    merge: (label) => `Merge into one ${label} file`,
    mergeHint: 'Images become pages in list order.',
    target: 'Target format',
    noTarget: 'These files have no target format in common. Select files of the same type together.',
    convert: 'Convert and save',
    converting: 'Converting…',
    needFiles: 'Add files to get started.',
    rejected: (names) => `Unsupported files were not added: ${names}`,
    converted: (count, place) => (count === 1 ? `Saved: ${place}` : `${count} files saved: ${place}`),
    failed: (list) => `Could not convert: ${list}`,
    reasons: { not_ready: 'this conversion is not added yet', error: 'the file could not be read or is damaged' },
  },
}

const TARGET_LABELS = { docx: 'Word', xlsx: 'Excel', pptx: 'PowerPoint' }

export const targetLabel = (target) => TARGET_LABELS[target] ?? target.toUpperCase()

export function formatSize(bytes, language) {
  const units = ['B', 'KB', 'MB', 'GB']
  let value = bytes
  let unit = 0
  while (value >= 1024 && unit < units.length - 1) {
    value /= 1024
    unit += 1
  }
  const number = new Intl.NumberFormat(language, { maximumFractionDigits: unit === 0 ? 0 : 1 }).format(value)
  return `${number} ${units[unit]}`
}
