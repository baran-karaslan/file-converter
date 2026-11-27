import { ArrowsDownUp, Moon } from '@phosphor-icons/react'

// Dil ve tema butonları 3. adımda çalışır hale gelecek.
export default function TopBar() {
  return (
    <header className="topbar">
      <div className="brand">
        <span className="brand-mark" aria-hidden="true">
          <ArrowsDownUp size={18} weight="bold" />
        </span>
        File Converter
      </div>
      <div className="tools">
        <div className="segmented" role="group" aria-label="Dil">
          <button type="button" aria-pressed="true">TR</button>
          <button type="button" aria-pressed="false">EN</button>
        </div>
        <button type="button" className="icon-button" aria-label="Temayı değiştir">
          <Moon size={18} weight="bold" aria-hidden="true" />
        </button>
      </div>
    </header>
  )
}
