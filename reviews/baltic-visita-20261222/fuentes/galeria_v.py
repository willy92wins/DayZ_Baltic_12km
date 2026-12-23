"""Cuaderno local de la visita. Las imágenes se leen del taller y no se incorporan al repositorio."""
from base_v import *
import base64,html
from PIL import Image
LUGARES=[["TO01","Tosno","Dispensario del ferrocarril","Los bancos vuelven a la pared. Las dos sillas quedan enfrentadas en recepción. Quité las láminas suspendidas, revestí el lateral de la escalera y subí el borde de la ventana junto al tejado.",{"plaza":"Acceso desde la calle","consulta":"Consulta y camilla","lavabo":"Lavabo de la consulta","espera":"Bancos y recepción","escalera":"Lateral de la escalera","archivo":"Archivo de la planta alta","umbral":"Hojas del vestíbulo","despacho":"Puesto de recepción","muebles":"Carro y estantería","hueco":"Ventana sobre la cubierta"}],["KR01","Kronstadt","Estación de salvamento marítimo","La puerta lateral desemboca a un lado de la escalera. Ensanché el rellano y despejé el giro sin retirar la protección. En el taller, el tornillo apoya en el tablero y la manivela queda libre por delante.",{"puertas":"Fachada del taller","redes":"Redes al abrigo del alero","radio":"Puesto de radio","taller":"Zona de trabajo","banco":"Tornillo y boyarines","escala":"Estructura de la escalera","rellano":"Subida al puesto de vigilancia","giro":"Giro entre tramos","salida":"Salida vista desde dentro","lateral":"Puerta desde el exterior","bajo":"Arranque del primer tramo"}],["PE01","Peterhof","Invernadero de los jardines","Sustituí el vidrio marrón, revisé la piel de los limones y el follaje y modelé la palanca de la puerta del horno. El acabado del hierro combina óxido y zonas de roce.",{"lunas":"Vidrio de la nave","cultivo":"Pasillo de cultivo","hojas":"Copa del limonero","macetas":"Macetas del banco","banco":"Terracota y sustrato","horno":"Cierre del horno","patio":"Acceso al patio","limon":"Piel y pedúnculo del limón"}],["SL01","Slantsy","Baños y vestuario de la mina","La caldera tiene una envolvente curva, aros, bridas y manómetro. La puerta superior lleva pintura gastada. La escalera conserva la separación respecto a la caldera.",{"duchas":"Duchas y desagües","taquillas":"Bancos y taquillas","caldera":"Caldera y primer tramo","subida":"Subida desde el vestuario","descanso":"Descansillo","salida":"Puerta superior","pasarela":"Pasarela exterior"}],["SI01","Sillamäe","Café acristalado del paseo","Rehice el cuerpo de la cafetera, los grupos, los tubos y la bandeja. Los paños de vidrio tienen roturas desiguales. La carta en estonio lleva pliegues, manchas y chinchetas.",{"sala":"Sala desde el paseo","cafetera":"Frente de la cafetera","tazas":"Caja y vajilla","cocina":"Paso de servicio","entrada":"Acceso desde la calle","menu":"Carta del café","golfo":"Paño frente al paseo","paño":"Detalle del vidrio roto","vapor":"Vaporizador y bandeja"}],["PU01","Pushkin","Liceo de las afueras","Revisé el encuentro del tabique con la entrada, la barandilla, la llegada a la galería y las ventanas. Queda por comprobar contigo la estabilidad de la entrada donde se cerró el cliente.",{"umbral":"Encuentro de puerta y pared","aula":"Pupitres del aula","profesor":"Pizarra y mapas","rellano":"Llegada a la planta alta","galeria":"Caja de escalera","avisos":"Tablón junto al aula","libro":"Libro sobre el pupitre","biblioteca":"Estantes y paso libre","entrada":"Entrada a la planta baja","pasillo":"Pasillo de la planta baja","galerialta":"Ventanas de la galería"}],["NI01","Nikolskoye","Horno de ladrillo y nave de secado","Cada arco tiene piezas radiales. Redondeé los herrajes de los hornos y detallé la vagoneta, las ruedas y los ladrillos de la carga.",{"hornos":"Frente de los dos hornos","boca":"Arco y boca de fundición","bajante":"Bajante y codo","corredera":"Portón corredero","vagoneta":"Vagoneta de carga","secadero":"Estantes de secado","barro":"Ladrillos en reposo","llanta":"Llanta y eje","impresion":"Huellas del molde"}],["VO01","Vólosovo","Cooperativa lechera","Las lecheras llevan asas y anclajes nuevos. Revisé la separación entre la báscula y el vidrio, el paso de lavado, las conexiones del depósito y el albarán de recepción.",{"lunas":"Fachada y cristales","bodega":"Recepción de la cooperativa","balanza":"Balanza del mostrador","caja":"Puesto tras el vidrio","lavado":"Zona de lavado","valvula":"Válvula y medidor","carga":"Paso desde el muelle","deposito":"Tuberías del depósito","albaran":"Albarán de entrega","lechera":"Asa y tapa de la lechera"}],["SO01","Sosnovy Bor","Baña comunal del pinar","Las telas cuelgan de los ganchos. Cambié el acabado de la estufa y trabajé las piedras, el paso de la chimenea y la zona de desagüe.",{"puerta":"Paso entre las dos hojas","toallas":"Toallas sobre los bancos","percheros":"Vestuario común","grifo":"Lavabos y cubos","vapor":"Sala de vapor","estufa":"Frente de fundición","desagüe":"Salida del lavabo","piedras":"Piedras de la estufa","bolsa":"Ganchos y tela"}],["GR01","Cooperativa del este","Báscula de carros de grano","La plataforma asienta sobre el terreno. El indicador lleva relieve por ambas caras, apoyo y ajuste trasero. En la caseta añadí una radio junto al puesto de pesaje.",{"eras":"Acceso desde las eras","tablero":"Tablero de rodadura","bascula":"Esfera del indicador","puesto":"Caseta del encargado","sacos":"Sacos y carretilla","ajuste":"Ajuste trasero","radio":"Radio de la caseta","avisos":"Avisos de pesaje"}],["AL01","Colmenar del sur","Colmenas con tejadillo","Trabajé las tapas, piqueras y uniones de las colmenas y añadí detalle al ahumador. El cubo gris descansa sobre cajas. Ajusté el asiento del bidón azul y de otros 57 bidones sobre tierra.",{"colmenar":"Conjunto del colmenar","piqueras":"Tejadillos y bancos","cuadros":"Cuadros bajo las colmenas","vuelo":"Tablas de vuelo","bidon":"Fondo del bidón azul","cubo":"Fondo del cubo gris","caja":"Apoyo sobre cajas","ahumador":"Fuelle del ahumador"}],["NA01","Narva","Portón del paso fronterizo","Las dos hojas del paso fronterizo comparten una acción y giran en sentidos opuestos. Las puertas independientes de la terminal y la garita mantienen sus propios mandos.",{"porton":"Portón cerrado","paso":"Las dos hojas abiertas"}]]
HEAD="""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Baltic · Taller de diciembre</title>
<style>
*{box-sizing:border-box}
:root{--ink:#182d30;--muted:#516261;--paper:#f3f1e9;--line:#c6ccc3;--accent:#a43c20;--sea:#164647}
body{margin:0;color:var(--ink);background:var(--paper);font:16px/1.48 'Segoe UI',system-ui,sans-serif}
html{scroll-padding-top:82px}
a{color:inherit;text-decoration:none}
button{color:inherit;font:inherit;cursor:pointer;background:transparent;border:0;padding:0}
:focus-visible{outline:3px solid #e97c52;outline-offset:3px}
.wrap{width:min(1420px,92vw);margin:auto}
header{background:#123d3e;color:#f5f2e7;padding:28px 0 42px}
.mast,.meta,figcaption,.dfoot,.dhead{display:flex;align-items:center;justify-content:space-between;gap:14px}
.code,.mast,.meta,.num,nav b,.dhead,footer,.count{font:600 12px/1.4 Consolas,monospace;text-transform:uppercase;letter-spacing:.11em}
.mast{padding-bottom:18px;border-bottom:1px solid #658481;color:#d4e5d7}
.mast svg{vertical-align:middle;margin-right:8px}
.intro{display:grid;grid-template-columns:1.15fr 1fr;gap:6%;align-items:end;margin-top:35px}
h1,h2{font:normal clamp(38px,5.4vw,82px)/1.01 Georgia,serif;letter-spacing:-.043em;margin:0}
header .intro p{max-width:48em;margin:0;color:#e3e7dd;font-size:clamp(16px,1.3vw,20px)}
header .code{display:block;color:#ffac82;margin-bottom:16px}
nav{position:sticky;z-index:5;top:0;background:#f3f1e9fa;border-bottom:1px solid var(--line)}
nav .wrap{overflow-x:auto;display:flex;scrollbar-width:thin;align-items:center;gap:4px;padding-block:9px}
nav a{font-size:14px;font-weight:600;white-space:nowrap;display:block;padding:11px 12px}
nav b{margin-right:5px;font-size:11px;color:var(--accent)}
nav a:hover,nav a.active{background:var(--ink);color:var(--paper)}nav a.active b,nav a:hover b{color:#ffb48c}
section{padding:42px 0 54px;border-bottom:1px solid var(--line)}
.details{display:grid;grid-template-columns:1.15fr 1fr;gap:6%;align-items:end;margin:0 0 24px}
.details p{color:#3f5352;margin:0;max-width:64ch;line-height:1.55}
section h2{font-size:clamp(38px,4.2vw,64px)}
section h3{margin:6px 0 0;font-size:clamp(17px,1.35vw,23px);line-height:1.35;font-weight:550}
.num{color:var(--accent);margin-bottom:13px}
.grid{display:grid;gap:24px 18px;grid-template-columns:repeat(3,minmax(0,1fr))}
.pair{grid-template-columns:repeat(2,minmax(0,1fr))}
article,figure{margin:0}
figure button{display:block;width:100%;text-align:left;position:relative;cursor:zoom-in}
figure button:after{content:'↗';font-size:19px;color:white;background:#133435ce;width:32px;text-align:center;line-height:32px;position:absolute;bottom:10px;right:10px;opacity:.86}
figure button:hover:after{background:var(--accent);opacity:1}
figure img{background:#dddcd4;display:block;width:100%;height:auto;aspect-ratio:1030/625}
figcaption{margin-top:9px;font-weight:550;font-size:15px;align-items:baseline}
figcaption .code{color:var(--muted);font-size:11px}
.meta{color:var(--muted);font-size:12px;line-height:1.45;margin-top:28px;flex-wrap:wrap}
.meta a{color:var(--accent)}
aside{padding:22px 0;color:var(--muted);border-bottom:1px solid var(--line);font-size:15px}
aside b{color:var(--ink)}
footer{color:var(--muted);padding:24px 0 48px;line-height:1.6}
dialog{background:#0d2021;color:#f5f2e7;padding:0;border:0;max-width:100vw;max-height:100dvh;width:100vw;height:100dvh;overflow:hidden}
dialog::backdrop{background:#0d2021}body:has(dialog[open]){overflow:hidden}
dialog[open]{display:flex;flex-direction:column;justify-content:space-between}
.dhead,.dfoot{padding:12px 3vw;min-height:62px}
.dhead{color:#c3d6c9}
.dhead button,.dfoot button{border:1px solid #67807c;padding:8px 14px;min-width:44px}
dialog button:hover{background:#2b5351}
.dfoot{justify-content:center;text-align:center}
.dfoot div{flex:1}
#big{flex:1 1 0;min-height:0;width:100%;height:100%;object-fit:contain;touch-action:pan-y}
@media(min-width:1450px){.grid:not(.pair){grid-template-columns:repeat(4,minmax(0,1fr))}}
@media(max-width:980px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.intro,.details{display:block}header .intro p,.details p{margin-top:18px}.details{margin-bottom:22px}nav a{padding:9px 10px}}
@media(max-width:600px){.grid{grid-template-columns:1fr}.mast,.meta,.code,.dhead{font-size:10px}.mast span:last-child{text-align:right}section{padding:30px 0}.dfoot{font-size:14px}.dfoot button{font-size:17px}.dfoot small{display:none}.dhead button{font-size:13px}.dhead,.dfoot{min-height:56px}header{padding-bottom:26px}}
</style></head>
<body id="inicio"><header><div class="wrap"><div class="mast"><span><svg width="35" height="22" aria-hidden="true" viewBox="0 0 35 22"><path d="M1 7L13 2l10 5 11-5M1 13l12-5 10 5 11-5M1 19l12-5 10 5 11-5" stroke="#ffac82" stroke-width="2.1" fill="none"/></svg>Baltic / 12 km</span><span>23 dic 2026 · Edición %ID%</span></div>
<div class="intro"><div><span class="code">11 lugares + Narva &nbsp; / &nbsp; 102 vistas</span><h1>Cuaderno de taller</h1></div>
<p>Desde la recepción de Tosno hasta el colmenar del sur. El recorrido sigue el orden de la visita y termina con el portón de Narva en sus dos posiciones.</p></div></div></header>
<nav aria-label="Ir a un lugar"><div class="wrap">%NAV%</div></nav>
<main class="wrap"><aside><b>Vistas de los modelos compilados.</b> El visor utiliza el relieve local y una iluminación de estudio. Omite la vegetación y el resto del entorno. El vidrio y los metales pueden cambiar de aspecto en DayZ. Abre una imagen para ampliarla y usa las flechas para recorrer la serie.</aside>"""
FOOT="""</main>
<footer class="wrap">Baltic · %ID% &nbsp; / &nbsp; Las interacciones y el recorrido en DayZ quedan para la visita manual.</footer>
<dialog id="visor" aria-label="Imagen ampliada">
<div class="dhead"><span id="sitio"></span><span id="total"></span><button type="button" id="cerrar" aria-label="Cerrar la imagen">Cerrar &nbsp;×</button></div>
<img id="big" alt="">
<div class="dfoot"><button type="button" id="prev" aria-label="Vista anterior">← <small>Anterior</small></button><div id="leyenda"></div><button type="button" id="next" aria-label="Vista siguiente"><small>Siguiente</small> →</button></div>
</dialog><script>
"use strict";
const q=s=>document.querySelector(s),all=s=>Array.from(document.querySelectorAll(s));
const imgs=all("figure img"), links=all("nav a"), places=all("section"), modal=q("#visor"), stage=q("#big");
let ix=0, finger=0,where=-1,ready=false;
function show(i){
 ix=(i+imgs.length)%imgs.length;
 const im=imgs[ix];
 stage.src=im.src;stage.alt=im.alt;
 q("#sitio").textContent=im.closest("section").querySelector("h2").textContent;
 q("#total").textContent=String(ix+1).padStart(3,"0")+" / "+imgs.length;
 q("#leyenda").textContent=im.alt;
 if(!modal.open)modal.showModal();
}
imgs.forEach((v,i)=>v.parentNode.addEventListener("click",()=>show(i)));
q("#prev").onclick=()=>show(ix-1);q("#next").onclick=()=>show(ix+1);
q("#cerrar").onclick=()=>modal.close();
modal.addEventListener("close",()=>stage.removeAttribute("src"));
modal.addEventListener("keydown",ev=>{
 if(ev.key==="ArrowLeft"||ev.key==="ArrowRight"){ev.preventDefault();show(ix+(ev.key==="ArrowRight"?1:-1));}
});
stage.addEventListener("touchstart",ev=>{finger=ev.touches[0].clientX;},{passive:true});
stage.addEventListener("touchend",ev=>{const d=ev.changedTouches[0].clientX-finger;if(Math.abs(d)>64)show(ix+(d<0?1:-1));},{passive:true});
function mark(){
 ready=false;let nxt=0;
 places.forEach((s,i)=>{if(s.getBoundingClientRect().top<innerHeight*.32)nxt=i;});
 if(innerHeight+scrollY>=document.documentElement.scrollHeight-4)nxt=places.length-1;
 if(where===nxt)return;
 where=nxt; links.forEach((a,i)=>{a.classList.toggle("active",i===nxt);if(i===nxt)a.setAttribute("aria-current","location");else a.removeAttribute("aria-current");});
 const el=links[nxt],p=el.parentNode,box=el.getBoundingClientRect(),area=p.getBoundingClientRect();
 if(box.right>area.right||box.left<area.left)p.scrollLeft+=box.left-area.left-(area.width-box.width)/2;
}
addEventListener("scroll",()=>{if(!ready){ready=true;requestAnimationFrame(mark);}},{passive:true});
mark();
</script></body></html>"""
def crear(r):
 datos=read(r/'control.json');cams=read(F/'camaras.json')
 versions=read(F/'versiones.json')
 assert list(cams)==KS==[v[0]for v in LUGARES[:-1]]
 versions['NA01']=datos['porton_narva']['version']
 nav=[];blocks=[];check={};number=0
 for ix,(k,lugar,nombre,nota,pies) in enumerate(LUGARES,1):
  if k=='NA01':
   dobles=1;simples=0
  else:
   x=datos['modelos'][k]
   assert x['modelo']==read(T/'piezas'/k/versions[k]/'nativo.json')['sha']
   assert set(cams[k])==set(pies)
   puertas=x['puertas'];n=len({p['paso']for p in puertas})
   dobles=len(puertas)-n;simples=n-dobles
  nums=f'{ix:02d}' if ix<12 else '+'
  nav.append(f'<a href="#{k}"><b>{nums}</b>{html.escape(lugar)}</a>')
  modo='grid pair' if len(pies)==2 else 'grid'
  block=[f'<section id="{k}"><div class="details"><div><div class="num">{"Anexo" if ix==12 else "Parada "+nums} &nbsp; / &nbsp; {len(pies)} vistas</div><h2>{html.escape(lugar)}</h2><h3>{html.escape(nombre)}</h3></div><p>{html.escape(nota)}</p></div><div class="{modo}">']
  for tag,pie in pies.items():
   number+=1
   name=k+'-'+tag+'.jpg';p=RES/'taller'/versions[k]/name
   assert p.resolve().is_relative_to(RES) and p.name==name
   with Image.open(p)as img:
    assert img.size==(1030,625)and img.format=='JPEG'
    img.load()
   raw=p.read_bytes()
   check[name]=code(raw)
   data=base64.b64encode(raw).decode('ascii')
   tit=html.escape(pie,quote=True)
   block.append(f'<figure><button type="button" aria-label="Ampliar. {tit}"><img width="1030" height="625" loading="lazy" decoding="async" alt="{tit}" src="data:image/jpeg;base64,{data}"></button><figcaption>{tit}<span class="code">{number:03d}</span></figcaption></figure>')
  msg=[]
  if dobles:msg.append('1 puerta doble' if dobles==1 else f'{dobles} puertas dobles')
  if simples:msg.append('1 puerta simple' if simples==1 else f'{simples} puertas simples')
  line=' &nbsp; · &nbsp; '.join(msg)if msg else 'Instalación al aire libre'
  block.append(f'</div><div class="meta"><span>{line}</span><a href="#inicio">Volver arriba ↑</a></div></section>')
  blocks.append(''.join(block))
 assert len(check)==number==102
 doc=(HEAD.replace('%NAV%',''.join(nav))+''.join(blocks)+FOOT).replace('%ID%',datos['mapa'][:8])
 archivo=output(OUT/'Baltic-Taller.html',doc)
 s=archivo.read_text('utf-8')
 assert s.count('<figure>')==102 and s.count('<section ')==12 and s.count('href="#')==24 and 'https://'not in s and 'http://'not in s
 assert [code(base64.b64decode(m[1],validate=True))for m in re.finditer(r'data:image/jpeg;base64,([^"]+)',s)]==list(check.values())
 ficha=dict(mapa=datos['mapa'],fichero=archivo.name,sha=sha(archivo),vistas=check,modo='Visor local de ODOL. No son capturas de DayZ.')
 save(r/'galeria.json',ficha)
 print(archivo,archivo.stat().st_size,ficha['sha'],len(check))
if __name__=='__main__':
 assert re.fullmatch(r'lote\d\d',sys.argv[1])
 crear(T/sys.argv[1])
