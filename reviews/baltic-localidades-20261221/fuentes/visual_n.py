"""Página local de fotografías originales. No requiere red, servidor ni bibliotecas de navegador."""
from html import escape
import json
def pagina(fotos,mapa,atlas=True):
 def rutas(k,d):
  a=f'<a href="Mapa.html#{d["sector"]}">Situar en el mapa</a><a href="Planos/{d["sector"]}.svg" target="_blank" rel="noopener">Plano local ↗</a>' if atlas else ''
  if atlas and d.get('enc'):a+=f'<a href="Pendientes.html#{d["enc"]}">Solar {d["enc"]}</a>'
  if atlas and d.get('enc'):a+=f'<a href="Entornos.html#{d["enc"]}">Barrio en 3D</a><a href="Plantillas.html#{d["enc"]}">Plantilla Blender</a>'
  if atlas and k in ('V74','V75','V76','V77','V78'):a+=f'<a href="Orilla3D.html#{k}">Comparar el relieve</a>'
  return a+f'<a href="{d["ruta"]}" download>{k} original ↓</a>'
 tarjetas=[];detalles=[]
 for key,d in fotos.items():
  g=escape(d['lugar'])
  titulo=escape(d['texto']);pie=escape(d['nota']);link=rutas(key,d)
  v=d['mapa'][:8]
  sx,sy=d['resolucion'];h=key+' · '+g
  marca=f'<b>{d["enc"]}</b>' if d.get('enc')else ''
  cambio=f'<span>Comparar</span>'if d.get('antes')else ''
  tarjetas.append(f'''<article data-key="{key}" id="{key}"><a class="portada" href="{d['ruta']}" aria-label="Ampliar {h}"><img width="{sx}" height="{sy}" src="{d['ruta']}" loading="lazy" decoding="async" alt="{titulo}"><small>{key} &nbsp; / &nbsp; {v}</small>{marca}{cambio}</a>
<div class="nota"><h2>{g}</h2><h3>{titulo}</h3><p>{pie}</p><div class="piezas">{link}</div></div></article>''')
  detalles.append({k:d[k] for k in ('lugar','sector','grupo','enc','texto','nota','ruta','mapa','actual','antes','mapa_antes')if k in d}|{'id':key,'enlaces':link})
 nav='<a href="Mapa.html">Mapa general ↗</a><a href="Pendientes.html">Ver encargos ↗</a>' if atlas else ''
 filas=json.dumps(detalles,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')
 header=f'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Baltic · Recorrido por las localidades</title>
<style>'''
 a=header+r'''
*{box-sizing:border-box}html{--teal:#16554e;--ink:#182f2e;--rust:#8d431f;--tan:#f4f3ed;--line:#c8d0c4;background:var(--tan);color:var(--ink);font:16px/1.49 "Segoe UI",sans-serif}body,h1,h2,h3,p{margin:0}button,input,a{font:inherit;color:inherit}button{background:none;border:none;cursor:pointer}a{text-underline-offset:3px}button:hover,a:hover{text-decoration:underline}button:focus-visible,input:focus-visible,a:focus-visible{outline:3px solid #e07727;outline-offset:3px}[hidden]{display:none!important}.inner{width:min(1550px,93%);margin:auto}header{color:#fff;background:var(--ink);border-top:6px solid #d88a55;padding:34px 0}.over,small{font-size:13px;font-weight:700;letter-spacing:.13em;text-transform:uppercase}.over{display:flex;align-items:center;justify-content:space-between;color:#bad7cb;gap:12px;flex-wrap:wrap}.over nav{display:flex;gap:22px;text-transform:none;letter-spacing:.02em;color:white;font-size:15px}h1{font-size:clamp(34px,4.2vw,66px);line-height:1.04;letter-spacing:-.043em;font-weight:660;margin:25px 0 16px}header p{max-width:84ch;color:#e0e9e1}header p a{font-weight:bold}.banda{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:16px 0;border-bottom:1px solid var(--line);margin-bottom:22px}#busca{border:1px solid #aeb8a9;border-radius:4px;padding:10px 12px;width:min(100%,268px);margin-right:1vw;background:#fdfdf9}#lista{display:flex;flex-wrap:wrap;gap:3px}#lista button{font-weight:550;padding:9px 13px;border-radius:4px}#lista [aria-pressed=true]{color:#fff;background:var(--teal)}output{margin-left:auto;font-variant-numeric:tabular-nums;font-weight:600;white-space:nowrap}main{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:26px 20px}article{display:flex;flex-direction:column;overflow:hidden;border:1px solid var(--line);border-radius:8px;background:#fff;scroll-margin-top:16px}.portada{position:relative;display:block;background:#d3d9cd;cursor:zoom-in}.portada:focus-visible{outline-offset:-4px}.portada img{display:block;width:100%;height:auto}.portada small,.portada b,.portada span{position:absolute;background:rgba(12,35,34,.91);color:#fff;border-radius:4px;font-size:12px;padding:4px 8px;line-height:1.45;letter-spacing:.08em}.portada small{top:12px;left:12px}.portada b{top:12px;right:12px;background:#ffca72;color:#1c3333}.portada span{bottom:12px;right:12px}.nota{padding:18px 20px 20px;display:flex;flex-direction:column;flex:1}h2{font-size:23px;letter-spacing:-.028em;line-height:1.2}h3{font-size:16px;margin:6px 0 8px;color:var(--rust);font-weight:650;line-height:1.3}.nota p{color:#44514c;margin-bottom:18px}.piezas{display:flex;flex-wrap:wrap;align-items:center;gap:6px 15px;color:var(--teal);font-size:14px;font-weight:600;margin-top:auto}.piezas a{white-space:nowrap}footer{margin:44px 0 60px;border-top:1px solid var(--line);padding-top:18px;display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px}footer p{max-width:80ch}#vacio{font-size:19px;padding:26px 0}#todo{text-decoration:underline;font-weight:bold}
html:has(dialog[open]){overflow:hidden}dialog{border:none;margin:0;padding:0;max-width:none;max-height:none;inset:0;width:100vw;height:100dvh;background:#101b1a;color:white;overflow:auto}dialog[open]{display:flex;flex-direction:column}dialog::backdrop{background:#0b1413}.acciones{display:flex;align-items:center;padding:11px 3%;gap:10px;justify-content:space-between;flex-wrap:wrap}.acciones button{padding:7px 12px;border:1px solid #7d9994;border-radius:4px;font-size:15px;line-height:1.5}.acciones button:hover{background:#234c49}#cuenta{font-variant-numeric:tabular-nums}#luz{display:flex;align-items:center;justify-content:center;flex:1 1 0;min-height:180px;background:#081211}#grande{max-height:100%;max-width:100%;height:100%;width:100%;object-fit:contain}#ficha{padding:17px 3% 23px}#ficha h2{color:#ffcb90}#ficha p{margin:5px 0 10px}#ficha .piezas{color:#cae2d9}.ant{color:#ffd39b}dialog #version{font-size:14px;color:#c0dbd2;margin-left:auto}
@media(min-width:1710px){main{grid-template-columns:repeat(4,minmax(0,1fr))}}@media(max-width:1100px){main{grid-template-columns:repeat(2,minmax(0,1fr))}.over{row-gap:15px}}@media(max-width:700px){main{grid-template-columns:minmax(0,1fr)}header{padding:22px 0 26px}.nota{padding:15px}#busca{width:100%;margin-right:0}#lista button{font-size:14px;padding:8px 9px}.acciones{gap:6px}.acciones button{padding:8px 11px}dialog #version{width:100%;order:8;margin:0}#ficha h2{font-size:19px}#ficha{font-size:15px}#ficha .piezas{font-size:13px}#ficha .piezas a{padding:3px 0}.acciones span.oculta{display:none}}@media(max-height:520px){#ficha{padding:9px 3%}#luz{min-height:61dvh}.acciones{padding-block:6px}}
</style>'''
 n=len(detalles);zonas=len({d['sector']for d in detalles});vivas=sum(d['actual']for d in detalles)
 nv=(f'{vivas} corresponden a la edición {mapa[:8]}. Las otras {n-vivas} conservan su versión de origen.' if vivas!=n else f'Todas corresponden a la edición {mapa[:8]}.')
 a+=f'''<body><header><div class="inner"><div class="over"><span>Baltic &nbsp; / &nbsp; Diario de campo</span><nav>{nav}</nav></div><h1>De la estación a la orilla del Ilmen</h1><p>{n} capturas originales de DayZ en {zonas} lugares. {nv} Abre una foto para ampliarla y usa las flechas para recorrer la selección.</p></div></header>
<div class="inner"><div class="banda"><input id="busca" type="search" aria-label="Buscar en las capturas" placeholder="Lugar, solar o número de vista"><div id="lista" role="group" aria-label="Filtrar por tipo de lugar"></div><output id="cuantas" aria-live="polite"></output></div><div hidden id="vacio">No hay resultados. <button id="todo">Ver todas las fotos</button></div><main>{''.join(tarjetas)}</main>
<footer><p>Los solares señalados en amarillo esperan su edificio o pieza de exterior. Las cámaras muestran una posición y una dirección por toma. El recorrido a pie se ha comprobado sobre la geometría del mapa.</p><a href="#busca">Volver a los filtros ↑</a></footer></div>
<dialog id="visor" aria-label="Fotografía ampliada"><div class="acciones"><button id="retro" aria-label="Vista anterior">← <span class="oculta">Anterior</span></button><span id="cuenta"></span><button id="avance" aria-label="Vista siguiente"><span class="oculta">Siguiente</span> →</button><button id="cambia" class="ant" hidden>Ver antes</button><span id="version"></span><button id="fin" autofocus>Cerrar ×</button></div><a id="luz" target="_blank" rel="noopener" title="Abrir la captura a tamaño original"><img id="grande" alt=""></a><div id="ficha"><h2></h2><p></p><div class="piezas"></div></div></dialog>
<script>const entradas={filas};'''
 a+=r'''
const $=q=>document.getElementById(q),norm=t=>t.toLocaleLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,""),etiquetas=['Todas','Cabeceras','Pueblos','Aldeas','Destinos','Solares','Orédezh'];
if(entradas.some(d=>d.antes))etiquetas.push('Comparar')
let filtro=0,visibles=entradas,idx=0,antes=false,actual=null;
function actualizar(){
 const txt=norm($('busca').value.trim()),local=/^(?:l[0-9]{4}|p[0-9]{2})$/.test(txt)
 visibles=entradas.filter(d=>{
  const ok=(!filtro||d.grupo===filtro||(filtro===5&&d.enc)||(filtro===6&&/^V7[4-8]$/.test(d.id))||(filtro===7&&d.antes))&&(local?norm(d.sector)===txt:norm([d.id,d.lugar,d.texto,d.nota,d.enc,d.sector].join(' ')).includes(txt))
  $(d.id).hidden=!ok;return ok
 })
 $('cuantas').textContent=visibles.length+' / '+entradas.length
 $('vacio').hidden=visibles.length>0
 Array.from($('lista').children).forEach((el,i)=>el.setAttribute('aria-pressed',String(i===filtro&&!(local&&filtro===0))))
}
etiquetas.forEach((v,j)=>{let b=document.createElement('button');b.textContent=v;b.onclick=()=>{if(!j||/^(?:L[0-9]{4}|P[0-9]{2})$/i.test($('busca').value.trim()))$('busca').value='';filtro=j;actualizar()};$('lista').append(b)})
$('todo').onclick=()=>{$('busca').value='';filtro=0;actualizar()}
$('busca').oninput=actualizar
function mostrar(){
 let d=visibles[idx];actual=d
 $('cuenta').textContent=(idx+1)+' / '+visibles.length
 $('cambia').hidden=!d.antes;$('cambia').textContent=antes?'Ver después':'Ver antes'
 $('version').textContent=d.id+'   /   '+(antes?'Antes · '+d.mapa_antes.slice(0,8):'DayZ · '+d.mapa.slice(0,8))
 let url=antes?d.antes:d.ruta;$('grande').src=url;$('luz').href=url;$('grande').alt=d.texto
 $('ficha').querySelector('h2').textContent=d.lugar+' · '+d.texto
 $('ficha').querySelector('p').textContent=d.nota
 $('ficha').querySelector('.piezas').innerHTML=d.enlaces
 if(!$('visor').open)$('visor').showModal()
 const solo=$('busca').value.trim().toUpperCase()===d.sector
 const destino='#'+(solo?d.sector+'-':'')+d.id
 if(location.hash!==destino)history.replaceState(null,'',destino)
}
function mover(n){idx=(idx+n+visibles.length)%visibles.length;antes=false;mostrar()}
function abrir(id){idx=visibles.findIndex(x=>x.id===id);if(idx<0){$('todo').click();idx=visibles.findIndex(x=>x.id===id)}if(idx>=0){antes=false;mostrar()}}
$('retro').onclick=()=>mover(-1);$('avance').onclick=()=>mover(1);$('fin').onclick=()=>$('visor').close()
$('cambia').onclick=()=>{antes=!antes;mostrar()}
$('visor').onkeydown=ev=>{if(['ArrowLeft','ArrowRight'].includes(ev.key)){ev.preventDefault();mover(ev.key==='ArrowRight'?1:-1)}}
$('visor').onclose=()=>{if(actual){let a=$(actual.id);a.scrollIntoView({block:'center'});a.querySelector('.portada').focus({preventScroll:true});history.replaceState(null,'','#')}} 
entradas.forEach(d=>$(d.id).querySelector('.portada').onclick=e=>{if(e.ctrlKey||e.shiftKey||e.altKey||e.metaKey)return;e.preventDefault();abrir(d.id)})
function directo(){
 const m=/^#(?:(L[0-9]{4}|P[0-9]{2})-)?(V[0-9]{2})$/.exec(location.hash)
 if(!m||!entradas.some(d=>d.id===m[2]&&(!m[1]||d.sector===m[1])))return
 filtro=0;$('busca').value=m[1]||'';actualizar();abrir(m[2])
}
actualizar();addEventListener('hashchange',directo);directo()
</script></body></html>'''
 return a.encode('utf8')
