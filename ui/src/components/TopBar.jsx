import { ArrowsDownUp, Moon, Sun } from '@phosphor-icons/react'

const LANGUAGES = ['tr', 'en']

export default function TopBar({ t, language, theme, onLanguage, onTheme }) {
  const toLight = theme === 'dark'
  return (
    <header className="topbar">
      <div className="brand">
        <span className="brand-mark" aria-hidden="true">
          <ArrowsDownUp size={18} weight="bold" />
        </span>
        Dosya Dönüştürücü
      </div>
      <div className="tools">
        <div className="segmented" role="group" aria-label={t.language}>
          {LANGUAGES.map((code) => (
            <button key={code} type="button" aria-pressed={language === code} onClick={() => onLanguage(code)}>
              {code.toUpperCase()}
            </button>
          ))}
        </div>
        <button
          type="button"
          className="icon-button"
          aria-label={toLight ? t.toLight : t.toDark}
          title={toLight ? t.toLight : t.toDark}
          onClick={() => onTheme(toLight ? 'light' : 'dark')}
        >
          {toLight ? <Sun size={18} weight="bold" aria-hidden="true" /> : <Moon size={18} weight="bold" aria-hidden="true" />}
        </button>
      </div>
    </header>
  )
}
