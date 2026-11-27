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
    target: 'Hedef format',
    noTarget: 'Bu dosyaların ortak bir hedef formatı yok. Aynı türden dosyaları birlikte seçin.',
    convert: 'Dönüştür ve kaydet',
    needFiles: 'Başlamak için dosya ekleyin.',
    rejected: (names) => `Desteklenmeyen dosyalar eklenmedi: ${names}`,
    savePlanned: (place) => `Kaydedilecek yer: ${place}. Dönüşüm motoru sonraki adımlarda eklenecek.`,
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
    target: 'Target format',
    noTarget: 'These files have no target format in common. Select files of the same type together.',
    convert: 'Convert and save',
    needFiles: 'Add files to get started.',
    rejected: (names) => `Unsupported files were not added: ${names}`,
    savePlanned: (place) => `Save location: ${place}. The conversion engine comes in a later step.`,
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
