"""docs/OGRETICI.md -> docs/OGRETICI.html (tek dosya; tarayıcıda açılır, yazdırılıp PDF yapılabilir).

Çalıştırma: .venv/python.exe -I docs/ogretici_html.py
Diyagramlar ve biçimlendirme için internet gerekir (marked ve mermaid CDN'den yüklenir).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
md = (ROOT / 'docs' / 'OGRETICI.md').read_text(encoding='utf-8')
title = md.splitlines()[0].lstrip('# ').strip()

PAGE = """<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
  :root { --accent: #7b2d3b; --bg: #faf6ef; --line: #eadfce; --muted: #7a6a5a; }
  * { box-sizing: border-box; }
  body { margin: 0; font: 16px/1.65 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; color: #2b2118; background: var(--bg); }
  nav { position: fixed; top: 0; left: 0; bottom: 0; width: 270px; overflow-y: auto; padding: 20px 16px; background: #fff; border-right: 1px solid var(--line); font-size: 14px; }
  nav b { display: block; margin-bottom: 10px; color: var(--accent); }
  nav a { display: block; padding: 4px 8px; border-radius: 6px; color: #2b2118; text-decoration: none; }
  nav a:hover { background: #f6e1da; }
  main { margin-left: 270px; max-width: 980px; padding: 24px 40px 80px; }
  h1 { color: var(--accent); font-family: Georgia, serif; }
  h2 { margin-top: 56px; padding-top: 12px; border-top: 3px solid var(--accent); color: var(--accent); }
  h3 { margin-top: 32px; }
  code { background: #f1e8da; padding: 1px 5px; border-radius: 4px; font-size: 0.92em; }
  pre { background: #2b2118; color: #f6efe3; padding: 14px 16px; border-radius: 10px; overflow-x: auto; font-size: 14px; line-height: 1.5; }
  pre code { background: none; padding: 0; color: inherit; }
  pre.mermaid { background: #fff; color: inherit; border: 1px solid var(--line); text-align: center; }
  table { border-collapse: collapse; width: 100%; margin: 14px 0; background: #fff; font-size: 14.5px; }
  th, td { border: 1px solid var(--line); padding: 7px 10px; text-align: left; vertical-align: top; }
  th { background: #f6e1da; }
  blockquote { margin: 16px 0; padding: 10px 16px; background: #fff7e0; border-left: 4px solid #e0a800; border-radius: 0 8px 8px 0; }
  details { margin: 18px 0; padding: 10px 16px; background: #eef6ee; border: 1px solid #cfe5cf; border-radius: 10px; }
  summary { cursor: pointer; font-weight: 700; }
  a { color: var(--accent); }
  @media (max-width: 900px) { nav { display: none; } main { margin-left: 0; padding: 16px; } }
  @media print {
    nav { display: none; } main { margin: 0; max-width: none; padding: 0; } body { background: #fff; }
    details { break-inside: avoid; } pre, table, pre.mermaid { break-inside: avoid; } h2 { break-before: page; }
  }
</style>
</head>
<body>
<nav id="toc"><b>İçindekiler</b></nav>
<main id="content"><p>Yükleniyor… (diyagramlar için internet bağlantısı gerekir)</p></main>
<script type="module">
import { marked } from 'https://cdn.jsdelivr.net/npm/marked@12/lib/marked.esm.js';
import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
const md = __MD__;
// GitHub ile aynı başlık adresleri: "## 9. Güvenlik" -> #9-güvenlik (dosya içi bağlantılar çalışsın)
const slug = (t) => t.toLowerCase().replace(/<[^>]+>/g, '').replace(/[^\\p{L}\\p{N}\\s-]/gu, '').trim().replace(/\\s/g, '-');
marked.use({ renderer: { heading(text, level) { return `<h${level} id="${slug(text)}">${text}</h${level}>`; } } });
const main = document.getElementById('content');
main.innerHTML = marked.parse(md);
for (const code of main.querySelectorAll('code.language-mermaid')) {
  const pre = document.createElement('pre');
  pre.className = 'mermaid';
  pre.textContent = code.textContent;
  code.parentElement.replaceWith(pre);
}
const toc = document.getElementById('toc');
for (const h of main.querySelectorAll('h2')) {
  const a = document.createElement('a');
  a.href = '#' + h.id;
  a.textContent = h.textContent;
  toc.appendChild(a);
}
mermaid.initialize({ startOnLoad: false, theme: 'neutral' });
// Diyagramlar tek tek, sırayla çizilir: toplu mermaid.run() bu sayfada bazı diyagramları boş bırakıyordu.
let n = 0;
for (const pre of main.querySelectorAll('pre.mermaid')) {
  const { svg } = await mermaid.render('diyagram-' + n++, pre.textContent);
  pre.innerHTML = svg;
}
// Yazdırırken / PDF'te "Kendini sına" cevapları kapalı kalmasın.
const openAll = () => main.querySelectorAll('details').forEach((d) => { d.open = true; });
window.addEventListener('beforeprint', openAll);
if (new URLSearchParams(location.search).has('pdf')) openAll();
document.body.dataset.ready = '1';
if (location.hash) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
</script>
</body>
</html>
"""

html = PAGE.replace('__TITLE__', title).replace('__MD__', json.dumps(md, ensure_ascii=False).replace('</', '<\\/'))
out = ROOT / 'docs' / 'OGRETICI.html'
out.write_text(html, encoding='utf-8')
print(f'Yazıldı: {out}')

# PDF: Edge'i görünmez (headless) açıp sayfayı yazdırır. "?pdf" cevap kutularını açık getirir;
# virtual-time-budget diyagramların çizilmesini bekler.
import subprocess
EDGE = Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
if EDGE.exists():
    pdf = out.with_suffix('.pdf')
    subprocess.run([str(EDGE), '--headless=new', '--disable-gpu', '--no-pdf-header-footer',
                    '--virtual-time-budget=30000', f'--print-to-pdf={pdf}', out.as_uri() + '?pdf'],
                   capture_output=True, timeout=120)
    print(f'Yazıldı: {pdf}' if pdf.exists() else 'PDF üretilemedi.')
