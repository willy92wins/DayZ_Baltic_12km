(() => {
  const fotos = Array.from(document.querySelectorAll('.foto'))
  const ver = document.querySelector('dialog')
  const im = ver.querySelector('img')
  let actual = 0
  function abrir(j) {
    actual = (j + fotos.length) % fotos.length
    const f = fotos[actual].querySelector('img')
    im.src = f.src
    im.alt = f.alt
    document.getElementById('nombre').textContent = fotos[actual].dataset.n + ' / ' + f.closest('figure').querySelector('figcaption').textContent
    if (!ver.open) ver.showModal()
  }
  fotos.forEach((f,i) => {f.onclick = () => abrir(i)})
  document.getElementById('anterior').onclick = () => abrir(actual - 1)
  document.getElementById('siguiente').onclick = () => abrir(actual + 1)
  document.getElementById('cerrar').onclick = () => ver.close()
  ver.addEventListener('keydown', e => {
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
      e.preventDefault()
      abrir(actual + (e.key === 'ArrowRight' ? 1 : -1))
    }
  })
  ver.addEventListener('click', e => {
    if (e.target === ver) ver.close()
  })
})()
