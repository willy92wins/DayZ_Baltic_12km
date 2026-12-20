(() => {
  const all = (selector, root = document) => Array.from(root.querySelectorAll(selector))
  const dialog = document.querySelector("dialog")
  const scenes = all("section[data-zona]")
  const shots = all("a[data-foto]")
  const toggles = all("[data-grupo]")
  const turn = document.getElementById("cambiar")
  const frame = dialog.querySelector("img")
  const caption = dialog.querySelector(".txt")
  let position = 0, visible = [], current, previous
  const label = a => a.closest("figure").querySelector("figcaption .num").textContent
  const zone = a => a.closest("section").dataset.zona
  function select(key) {
    document.body.classList.toggle("actual", key === "ultima")
    toggles.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.grupo === key)))
    visible = shots.filter(a => {
      const match = key === "*" || key === zone(a) ||
        (key === "ultima" && a.dataset.entrega === "1") || (key === "F" && ["W","E"].includes(zone(a)))
      a.closest("figure").hidden = !match
      return match
    })
    for (const section of scenes) {
      const showing = all("figure:not([hidden])", section)
      section.hidden = !showing.length
      const tag = section.querySelector(".num")
      tag.textContent = tag.textContent.split("/")[0].trim()+" / "+String(showing.length).padStart(2,"0")+" fotos"
      showing.forEach((f,i) => f.classList.toggle("t", showing.length > 2 && showing.length % 2 && i < 3))
    }
  }
  function show(a) {
    current = a
    const box = a.closest("figure")
    frame.alt = box.querySelector("h3").textContent
    frame.src = a.href
    document.getElementById("original").href = a.href
    const meta = document.createElement("span")
    meta.textContent = box.querySelector(".meta").textContent
    caption.replaceChildren((position+1)+" / "+visible.length+"   ·   "+label(a)+"   "+frame.alt, meta)
    const series = shots.filter(b => label(b) === label(a)).sort((a,b) => a.href.localeCompare(b.href))
    previous = series.length > 1 ? series[(series.indexOf(a)+1)%series.length] : null
    turn.hidden = !previous
    if (previous) turn.textContent = "Comparar " + String(series.indexOf(a)+1) + "/" + series.length
    if (!dialog.open) dialog.showModal()
  }
  function move(delta) {
    position = (position+delta+visible.length)%visible.length
    show(visible[position])
  }
  shots.forEach(a => a.addEventListener("click", e => {
    if (e.altKey || e.ctrlKey || e.shiftKey || e.metaKey || e.button !== 0) return
    e.preventDefault()
    position = visible.indexOf(a)
    show(a)
  }))
  toggles.forEach(b => b.addEventListener("click", () => {
    select(b.dataset.grupo)
    document.querySelector("main").scrollIntoView()
    const nav = document.querySelector("nav [aria-pressed=true]")
    if (nav) nav.scrollIntoView({block:"nearest",inline:"center",behavior:"instant"})
  }))
  const red = document.getElementById("red")
  const modo = document.getElementById("modomapa")
  modo.onclick = () => {
    red.hidden = !red.hidden
    all(".pin").forEach(pin => { pin.hidden = !red.hidden })
    modo.textContent = red.hidden ? "Mostrar los 16 oficios" : "Mostrar los hitos"
    modo.setAttribute("aria-pressed",String(!red.hidden))
  }
  all("button.punto").forEach(pin => pin.addEventListener("click", () => {
    const obj = shots.find(a => label(a) === pin.dataset.id)
    select(zone(obj))
    position = visible.indexOf(obj)
    show(obj)
  }))
  dialog.addEventListener("keydown", e => {
    if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
      e.preventDefault()
      move(e.key === "ArrowLeft" ? -1 : 1)
    }
  })
  document.getElementById("anterior").onclick = () => move(-1)
  document.getElementById("siguiente").onclick = () => move(1)
  document.getElementById("cierre").onclick = () => dialog.close()
  turn.onclick = () => { if (previous && previous !== current) show(previous) }
  dialog.addEventListener("click", e => { if (e.target === dialog) dialog.close() })
  dialog.addEventListener("close", () => frame.removeAttribute("src"))
  select("*")
})()
