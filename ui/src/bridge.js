// Python köprüsü (pywebview) hazır olduğunda API nesnesini verir.
let ready = null

export function pythonApi() {
  ready ??= new Promise((resolve) => {
    if (window.pywebview?.api) resolve(window.pywebview.api)
    else window.addEventListener('pywebviewready', () => resolve(window.pywebview.api), { once: true })
  })
  return ready
}
