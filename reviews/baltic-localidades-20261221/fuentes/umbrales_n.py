WEB=r'''<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Baltic · Umbrales y recorrido de la báscula</title>
<style>
*{box-sizing:border-box}html{--fg:#183532;--bg:#f4f3ec;--ln:#cdd3c6;--te:#16665c;--ox:#a53e16;--pf:#425c54;font:16px/1.45 "Segoe UI",sans-serif;background:var(--bg);color:var(--fg)}body,h1,h2,h3,p{margin:0}
header{background:#193834;color:#fff;border-top:5px solid #c77743}
header>div,main{max-width:1260px;margin:auto;padding:17px 30px}
header>div,.fila{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
a{color:inherit;text-underline-offset:4px}small,.tag{font-size:12px;letter-spacing:1.55px;font-weight:700;text-transform:uppercase}nav{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:14px}
button,input,select{font:inherit;color:inherit}button,select{padding:9px 13px;border:1px solid #aebfae;background:#fffef9;border-radius:4px;text-align:left;cursor:pointer}select{font-size:17px;font-weight:600;max-width:100%}button[aria-pressed=true]{color:white;background:var(--te);border-color:var(--te)}
button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible{outline:3px solid #e07f46;outline-offset:3px}button:hover,select:hover{border-color:var(--te)}
main{padding-top:27px}.tag{color:var(--te)}h1{font:500 clamp(31px,3.8vw,48px)/1.1 Georgia,serif;letter-spacing:-.7px;margin:9px 0}
#datos{color:var(--pf);font-variant-numeric:tabular-nums;margin:10px 0 23px}
.cuerpo{display:grid;grid-template-columns:42% 1fr;gap:16px;align-items:start}
section{padding:18px 20px;background:#fffef9;border:1px solid var(--ln);border-radius:8px;min-width:0}
svg{display:block;width:100%;height:auto}h2{font-size:20px;letter-spacing:-.2px;font-weight:620;line-height:1.26}h3{font-size:16px}
#modelo{background:linear-gradient(#ecf2e9,#f9f8ee);margin:14px auto;cursor:grab;touch-action:none;border-radius:6px;max-width:510px}
#modelo:active{cursor:grabbing}#giro{width:100%;accent-color:var(--te)}#corte{margin-top:10px}
#fila{display:flex;flex-wrap:wrap;gap:5px;margin:17px 0 10px}#fila button{font-size:14px}
#marcas{margin:14px 0 12px;display:grid;grid-template-columns:1fr 1fr;gap:11px 20px;font-variant-numeric:tabular-nums}
#marcas div{border-top:1px solid var(--ln);padding-top:6px}#marcas span{font-size:13px;color:var(--pf);display:block}
#marcas b{font-size:20px;font-weight:600;display:block}
.gris,footer{font-size:14px;color:var(--pf);margin:10px 0}
footer{padding:8px 0 18px}#descargar{background:var(--te);color:#fff;text-decoration:none;padding:10px 17px;border-radius:4px;font-weight:600}
#nota{background:#f1f3eb;padding:11px 15px;border-left:3px solid var(--te)}
.verde,.marron{font-size:14px}.verde:before,.marron:before{display:inline-block;width:25px;border-top:3px solid var(--te);content:'';margin-right:7px;vertical-align:middle}.marron:before{border-top:2px dashed #9d5a28}
@media(max-width:850px){.cuerpo{grid-template-columns:1fr}#modelo{max-width:400px}main,header>div{padding:16px}section{padding:15px}#fila{margin-top:12px}#marcas b{font-size:18px}.fila{gap:7px}button,select{min-height:42px}}
</style>
<header><div><small>Baltic &nbsp; / &nbsp; Taller · 14 solares</small><nav><a href="Umbrales.csv" download>Tabla de los 28 pasos ↓</a><a href="Umbrales.json" download>Datos ↓</a></nav></div></header>
<main><div class="fila"><div class="tag" id="etiqueta"></div><select id="opcion" aria-label="Edificio o pieza"></select></div>
<div class="fila"><h1 id="titulo"></h1><a download id="descargar">Descargar OBJ ↓</a></div>
<p id="datos"></p>
<div class="cuerpo">
<section>
<div class="fila"><h2>Implantación</h2><button id="real">Escala real</button></div>
<svg id="modelo" viewBox="0 0 500 345" role="img" aria-label="Guías de las dos entradas en perspectiva"></svg>
<div class="fila"><label for="giro">Girar la planta</label><span class="gris" id="escala"></span></div>
<input type="range" min="-180" max="180" step="1" value="-26" id="giro">
<p class="gris" id="ayuda"></p>
</section>
<section>
<h2 id="nombre"></h2>
<div id="fila"></div>
<svg id="corte" role="img" aria-label="Perfil de contacto con el suelo"></svg>
<div class="fila"><span class="verde" id="ley"></span><span class="marron">Suelo de Baltic</span></div>
<div id="marcas"></div>
<p id="nota"></p>
</section>
</div>
<footer>Guías de modelado en metros, con Y vertical y frente hacia −Z. Comparten origen con Solar.obj. La línea discontinua sigue la tierra del mapa compilado. El gráfico amplía la altura para distinguir centímetros. Las guías son referencias de trabajo. Exclúyelas de la exportación del edificio. <span id="sello"></span></footer>
</main><script>
const data=TEXTO_BALTIC, $=id=>document.getElementById(id), num=(x,p=2)=>(Math.abs(x)<.00001?0:x).toLocaleString('es-ES',{maximumFractionDigits:p}), pts=v=>v.map(r=>r.join(',')).join(' ')
let solar,real=false,foco=0
const form=$('opcion')
for(let k in data.guias){let g=data.guias[k];form.add(new Option(k+' · '+g.ciudad,k))}
const esG=()=>solar.id==='GR01',esA=()=>solar.id==='AL01'
function figura(){
 const giro=$('giro').value*Math.PI/180, c=Math.cos(giro),s=Math.sin(giro),z=solar.fondo/2,x=solar.ancho/2,esc=real?1:esG()?48:Math.min(16,Math.max(4,1.52/Math.max(...solar.pasos.map(v=>v.mayor))))
 const iso=([a,b,d])=>[(a*c+d*s),-(d*c-a*s)*.56-b*.83*esc]
 const base=[[-x,0,-z],[x,0,-z],[x,0,z],[-x,0,z]],ajuste=base.concat(solar.vertices).map(iso),u=ajuste.map(p=>p[0]),v=ajuste.map(p=>p[1])
 const k=Math.min(426/(Math.max(...u)-Math.min(...u)),254/Math.max(.5,Math.max(...v)-Math.min(...v))),mx=(Math.max(...u)+Math.min(...u))/2,my=(Math.max(...v)+Math.min(...v))/2
 function xy(p){let [a,b]=iso(p);return [+(250+(a-mx)*k).toFixed(2),+(174+(b-my)*k).toFixed(2)]}
 const linea=(p,q,co,w=1.2,d='')=>'<path d="M'+xy(p)+'L'+xy(q)+'" stroke="'+co+'" stroke-width="'+w+'" '+(d?'stroke-dasharray="'+d+'"':'')+'/>'
 let html='<polygon points="'+pts(base.map(xy))+'" fill="#dce5d2" fill-opacity=".92" stroke="#647a6d" stroke-width="1.25"/>'
 for(let i=1;i<6;i++)html+=linea([-x+i*x/3,0,-z],[-x+i*x/3,0,z],'#afbfac',.75)
 for(let i=1;i<4;i++)html+=linea([-x,0,-z+i*z/2],[x,0,-z+i*z/2],'#afbfac',.75)
 html+=linea(base[0],base[1],'#a85e38',3.3)
 for(let f of solar.caras){
  let p=f.map(j=>solar.vertices[j]),co=esA()?'#738456':'#247769'
  if(!esG()&&!esA()&&((p[0][2]>0)!==(foco===1)))co='#719c92'
  let t=p.map(xy);html+='<polygon points="'+pts(t)+'" stroke="#185449" stroke-width=".58" fill="'+co+'"/>'
 }
 if(esG()){
  const m=data.tabla.firmes[foco]
  let line=data.tabla.eje.map((a,i)=>[a,m.guia[i],m.z]).filter(p=>Math.abs(p[0])<=5)
  html+='<polyline points="'+pts(line.map(xy))+'" fill="none" stroke="#ffce76" stroke-width="3.1"/>'
 }
 for(let [i,p]of solar.pasos.entries()){
  let [a,b,d]=p.origen,h=xy([a,b,d])
  html+=linea([a,0,d],[a,b,d],'#784929',2,'3 3')
  html+='<circle cx="'+h[0]+'" cy="'+h[1]+'" r="13" fill="'+(foco===i&&!esG()?'#a14420':'#183532')+'"/><text x="'+h[0]+'" y="'+(h[1]+4.7)+'" text-anchor="middle" fill="white" font-size="14" font-weight="700">'+(i+1)+'</text>'
 }
 $('modelo').innerHTML=html
 $('escala').textContent='Altura × '+num(esc,1)
 $('real').setAttribute('aria-pressed',String(real))
 $('real').textContent=real?'Ampliar altura':'Escala real'
 $('ayuda').textContent=(esG()?'La línea amarilla sigue la rodada elegida. La cara oeste lleva el número 1. ':esA()?'El pasillo queda a ras de tierra. ':'El número 1 indica la entrada principal. ' )+'El trazo cobrizo indica el frente −Z. Arrastra la planta para girarla.'
}
function corte(){
 const p=esG()?data.tabla.firmes[foco]:solar.pasos[foco],svg=$('corte')
 const w=Math.max(266,Math.floor(svg.getBoundingClientRect().width)),a=49,b=w-14,n=p.guia.length
 svg.setAttribute('viewBox','0 0 '+w+' 197')
 const izq=esG()?-6:0,der=esG()?6:p.largo
 const bajo=100*Math.min(...p.suelo,...p.guia),paso=bajo<-36?10:bajo<-18?5:bajo<-9?2.5:bajo<-4.5?2:1,lim=Math.floor((bajo-.1)/paso)*paso
 const X=x=>a+(b-a)*(x-izq)/(der-izq),Y=y=>19+136*y/lim
 let linea=vs=>vs.map((v,i)=>[X(izq+(der-izq)*i/(n-1)).toFixed(2),Y(v*100).toFixed(2)])
 let g=linea(p.guia),t=linea(p.suelo)
 let s='<polygon points="'+pts([...g,...t.slice().reverse()])+'" fill="#bad8c2"/><polygon points="'+pts([...t,[b,161],[a,161]])+'" fill="#e9ddc9"/>'
 let lab=(x,y,n,p='middle')=>'<text x="'+x+'" y="'+y+'" font-size="12" font-weight="550" text-anchor="'+p+'" fill="#496158">'+n+'</text>'
 for(let y=0;y>=lim;y-=paso)s+=lab(a-7,Y(y)+4,num(y),'end')+'<path d="M'+a+' '+Y(y)+'H'+b+'" stroke="#91a390" opacity=".55"/>'
 s+=lab(7,11,'cm','start')
 if(esG())for(let x of [-5,-3.6,3.6,5])s+='<path d="M'+X(x)+' 9V161" stroke="#847f69" stroke-dasharray="3 4"/>'
 for(let x of esG()?[-6,-3.6,0,3.6,6]:[0,der/2,der]){
  s+=lab(X(x),181,num(x,3)+' m',x===izq?'start':x===der?'end':'middle')
 }
 s+='<polyline points="'+pts(g)+'" fill="none" stroke="#16665c" stroke-width="3"/><polyline points="'+pts(t)+'" stroke="#965124" stroke-width="1.8" fill="none" stroke-dasharray="5 5"/>'
 svg.innerHTML=s
 let datos=esG()?[['Longitud de cada transición','1,40 m'],['Tramo horizontal','7,20 m'],['Pendiente máxima de la guía',num(100*data.tabla.pendiente,2)+' %'],['Unión de los extremos','A ras del suelo']]:
 [['Ancho libre',num(p.luz)+' m'],[esA()?'Medio pasillo':'Longitud de la transición',num(p.largo)+' m'],['Terreno en el centro',num(-p.desnivel*100)+' cm'],[esA()?'Pendiente en el suelo':'Pendiente máxima',num(p.paso*100)+' %']]
 $('marcas').innerHTML=datos.map(([a,b])=>'<div><span>'+a+'</span><b>'+b+'</b></div>').join('')
 $('nota').textContent=solar.notas
 $('ley').textContent=esG()?'Rodadura propuesta':esA()?'Pasillo natural':'Superficie propuesta'
}
function elegir(i){
 foco=i;
 Array.from($('fila').children).forEach((el,j)=>el.setAttribute('aria-pressed',String(i===j)))
 figura();corte()
}
function inicio(){
 solar=data.guias[location.hash.slice(1)]||data.guias.GR01;
 if(!solar.id)solar=data.guias.GR01
 form.value=solar.id
 $('titulo').textContent=solar.titulo
 $('etiqueta').textContent=solar.fase+' · '+solar.ciudad
 $('datos').textContent=solar.id+'   /   '+num(solar.ancho)+' × '+num(solar.fondo)+' m   ·   Cota de referencia '+num(solar.xyz[1],3)+' m   ·   '+(esG()?'El eje X recorre la plataforma de oeste a este.':esA()?'El paso sigue el terreno.':'El interior queda en Y local 0.')
 $('descargar').href=solar.ruta
 $('descargar').textContent=solar.id+' · OBJ ↓'
 $('nombre').textContent=esG()?'Rodadura de oeste a este':esA()?'Pasillo entre colmenas':'Desde la fachada hacia el interior'
 $('fila').replaceChildren()
 const lista=esG()?['Sur','Z −0,85','Eje','Z +0,85','Norte']:solar.pasos.map((p,j)=>(j+1)+' · '+p.nombre)
 lista.forEach((v,j)=>{let b=document.createElement('button');b.textContent=v;b.onclick=()=>elegir(j);$('fila').append(b)})
 $('sello').textContent='WRP '+data.mundo.slice(0,8)+'.'
 $('giro').value=esG()?-16:-28;real=false
 elegir(esG()?2:0)
}
let vuelta=null,modelo=$('modelo')
modelo.addEventListener('pointerdown',e=>{modelo.setPointerCapture(e.pointerId);vuelta=[e.clientX,+$('giro').value]})
modelo.addEventListener('pointermove',e=>{if(!vuelta)return;let ang=vuelta[1]+(e.clientX-vuelta[0])*.65;$('giro').value=((ang+540)%360)-180;figura()})
modelo.addEventListener('lostpointercapture',()=>vuelta=null)
$('real').onclick=()=>{real=!real;figura()}
$('giro').oninput=figura
form.onchange=()=>location.hash=form.value
addEventListener('hashchange',inicio)
addEventListener('resize',corte)
inicio()
</script></html>'''
