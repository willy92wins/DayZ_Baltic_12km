PAGINA=r'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light">
<title>Encargos de Baltic · Taller de modelos</title><style>
*{box-sizing:border-box}body{margin:0;background:#f4f2e9;color:#172e29;font:15px/1.49 system-ui,sans-serif}
button,select{font:inherit;color:inherit;cursor:pointer}button,select{border:1px solid #bdc5b7;padding:9px 14px;background:#fffef9;border-radius:7px;font-size:14px;font-weight:595;transition:background .15s}
button:hover{background:#e2eee6}button:focus-visible,canvas:focus-visible{outline:3px solid #d87c3a;outline-offset:3px}
h1,h2,h3,p{margin:0}h1{font:600 clamp(26px,3vw,40px)/1.07 Georgia,serif;letter-spacing:-.7px}b{font-weight:680}
.top{background:#123a33;color:#fffdf1}.bar,.page{max-width:1450px;margin:auto;padding:16px clamp(16px,3vw,46px)}
.bar,.between,.actions{display:flex;align-items:center;gap:12px;flex-wrap:wrap}.bar,.between{justify-content:space-between}
.sign{display:flex;gap:14px;align-items:center}.sign svg{width:37px;height:40px}.brand{font:700 19px/1.1 Georgia,serif;letter-spacing:1.5px}
.sm{font:600 11px/1.4 ui-monospace,Consolas,monospace;text-transform:uppercase;letter-spacing:1px}
.intro{font-size:13px;color:#d4e4d7;margin-top:3px}.down{color:#143830;background:#f9c96b;border-color:#f9c96b}.down:hover{background:#ffd888}
.clear{background:transparent;color:#ebf3eb;border-color:#61837b}.clear:hover{background:#23544b}
.page{padding-top:26px;display:grid;grid-template-columns:277px minmax(0,1fr);align-items:start;gap:32px}
.menu{display:grid;gap:3px;grid-template-columns:1fr}.menu button{padding:9px 11px;display:flex;align-items:center;gap:12px;border:1px solid transparent;text-align:left;background:transparent;line-height:1.25}
.menu button:hover{background:#eaeae0}.menu .sm{color:#6c776a;font-weight:600;letter-spacing:.7px;padding:13px 10px 4px;border-top:1px solid #d4d7cc;margin-top:7px}
.menu .sm:first-child{padding-top:0;border-top:none}.menu button[aria-current="true"]{background:#dce7dc;border-color:#bacdbb}
.menu em{font:600 12px Consolas,monospace;letter-spacing:.2px;color:#37594d}
.menu small{display:block;color:#546a5f;font-size:12px;font-weight:450;margin-top:2px}.menusmall{display:none}
main{min-width:0}.tag{color:#7b421f;margin:6px 0 6px}.titulo{align-items:flex-start;display:flex;gap:14px;justify-content:space-between}
.pager{display:flex;flex-shrink:0;gap:5px}.pager button{font-size:21px;padding:4px 11px}.nota{max-width:875px;margin:11px 0 16px;color:#39594e;font-size:15px}
.figure{position:relative;background:#e6ebe2;border:1px solid #c5cec0;border-radius:12px;overflow:hidden}
canvas{display:block;width:100%;height:clamp(280px,34vh,410px);cursor:grab;touch-action:pan-y}canvas:active{cursor:grabbing}
.toolbar{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:7px;padding:11px 15px 0}
.segment{display:flex;flex-wrap:wrap;gap:5px}.segment button{font-size:12px;padding:6px 10px;border-color:#b9c9b8;background:#eef2ea}.segment button[aria-pressed=true],.solid{background:#174d42;color:white;border-color:#174d42}
button.solid:hover{background:#216553}
.foot{padding:0 15px 12px;color:#456355;font-size:12px;display:flex;gap:6px 15px;justify-content:space-between;flex-wrap:wrap}
.stat{display:grid;grid-template-columns:repeat(4,1fr);margin:14px 0;padding:13px 0;border-top:1px solid #cbd4c8;border-bottom:1px solid #cbd4c8}
.stat>div{padding:0 17px;border-left:1px solid #cbd4c8}.stat>div:first-child{border:0;padding-left:0}.stat b{display:block;line-height:1.6;font-size:19px;font-variant-numeric:tabular-nums}
small{font-size:12px;color:#456153}.stat small{display:block}
.trama{display:grid;gap:22px;grid-template-columns:minmax(0,1fr) minmax(240px,1fr);margin:19px 0}
h2{font-size:17px;margin-bottom:5px}.trama p{color:#365247;font-size:14px}
.card{padding:16px;border:1px solid #c8cfc0;border-radius:9px;background:#fffdf7;margin-bottom:16px}
#estado{min-height:1.5em;color:#215546;margin-top:9px;font-size:13px}.str{font-family:Consolas,monospace;font-size:12px;color:#436054}
button{min-height:34px}.assist{color:#436054;font-size:13px;padding:4px 0 6px}
aside>p,footer{font-size:13px;line-height:1.55;border-top:1px solid #cbd4c8;margin:16px 0;padding:15px 0;color:#52675b}
summary{cursor:pointer;color:#285249;font-weight:590;font-size:14px}
textarea{margin-top:11px;border:1px solid #b5c5b6;display:block;width:100%;font:14px/1.52 ui-monospace,Consolas,monospace;resize:vertical;border-radius:6px;height:300px;background:#f5f4ed;color:#153832;padding:11px}
@media(max-width:1090px){.page{grid-template-columns:220px minmax(0,1fr);gap:22px}.stat>div{padding:0 9px}.stat b{font-size:16px}.page{padding-left:19px;padding-right:19px}.toolbar{padding:9px 10px 0}.menu button{padding:7px 4px;gap:8px}.menu small{font-size:11px}}
@media(max-width:820px){aside{display:none}.page{display:block;padding:14px}.menusmall{display:block;margin-bottom:16px}.menusmall select{display:block;width:100%;margin-top:4px;font-size:15px}.stat{grid-template-columns:1fr 1fr;gap:12px}.stat>div:nth-child(odd){padding-left:0;border:none}.stat b{font-size:18px}.trama{grid-template-columns:1fr;gap:15px}.intromark{display:none}.bar{padding:13px 15px}.actions{gap:7px}.actions button{font-size:13px;padding:8px 11px}canvas{height:clamp(240px,63vw,345px)}.pager button{font-size:17px;padding:5px 8px}.toolbar>.sm{font-size:10px}.titulo{gap:8px}.stat>div{padding-right:0}.foot{padding:0 9px 10px}}
</style>
<body><header class="top"><div class="bar"><div class="sign"><svg viewBox="0 0 38 40" aria-hidden="true"><path d="M3 31V13L19 4 35 13V31L19 38Z M3 13L19 21 35 13M19 21V38" stroke="#f0c16f" fill="none" stroke-width="1.8"/><path d="M11 17V11L19 8 27 11V17M11 20V28L14 30" stroke="#fff5d5" fill="none" stroke-width="1.5"/></svg><div><div class="brand">BALTIC &nbsp; / &nbsp; Taller</div><div class="intro">9 edificios · 2 piezas de exterior · 3 en curso</div></div></div>
<div class="actions"><button id="tabla" class="clear">Lista CSV ↓</button><button id="todos" class="down">14 encargos en ZIP ↓</button></div></div></header>
<div class="page"><aside><nav id="menu" class="menu" aria-label="Encargos"></nav><p>San Petersburgo y el metro quedan para diseño conjunto. La posible ampliación del búnker P08 sigue sin encargo.</p></aside>
<main><label class="menusmall"><span class="sm">Selecciona un encargo</span><select id="selector"></select></label>
<div class="sm tag" id="fase"></div><div class="titulo"><h1 id="titulo"></h1><div class="pager"><button id="prev" title="Anterior" aria-label="Anterior">←</button><button id="next" title="Siguiente" aria-label="Siguiente">→</button></div></div>
<p class="nota" id="resumen"></p>
<div class="figure"><div class="toolbar"><div class="sm" id="medidas"></div><div class="segment" id="vistas"><button id="isom">3D</button><button id="planta">Planta</button><button id="frente">Frente</button><button id="atras">Trasera</button></div></div>
<canvas id="vista" tabindex="0" aria-label="Guía a escala del solar y los dos pasos. Arrastra para girar o usa las flechas del teclado."></canvas>
<div class="foot"><span>Arrastra para girar · Y vertical · Frente hacia −Z</span><span id="descripcion"></span></div></div>
<div class="stat" id="pasos"></div>
<div class="card"><div class="actions"><button class="solid" id="zip"></button><button id="copiar"></button><button id="txt">Texto ↓</button></div><p id="estado" aria-live="polite"></p>
<details id="encargo"><summary>Leer y seleccionar las instrucciones</summary><textarea id="instrucciones" readonly spellcheck="false" aria-label="Instrucciones para entregar con el ZIP"></textarea></details></div>
<div class="trama"><div><h2>Carácter de la pieza</h2><p id="detalle"></p></div><div><h2>Encuentro con el suelo</h2><p id="apoyo"></p></div></div>
<div class="str" id="origen"></div>
<footer>El trazo señala los límites de la reserva y la altura propuesta. La luz horizontal y las rampas se leen de las guías OBJ. La altura de los marcos es orientativa. Abre <b>Abrir.html</b> en el ZIP extraído para consultar los perfiles. Las medidas están en metros. Se conservan por separado los edificios ya encargados y el futuro proyecto de la capital.</footer>
</main></div>
<script>
"use strict";
const {items:obras,tabla}=GEOMETRIA_BALTIC;
const fuente="ARCHIVO_BALTIC", $=id=>document.getElementById(id);
let actual=0, modo='isom', giro=-.47, incl=.49, arranque=null, bytes;
const format=(x,n=2)=>Number(x).toLocaleString('es-ES',{maximumFractionDigits:n,minimumFractionDigits:n,useGrouping:false});
const num=x=>Number(x).toLocaleString('es-ES',{maximumFractionDigits:2,useGrouping:false});
function contenido(pos){if(!bytes)bytes=Uint8Array.from(atob(fuente),c=>c.charCodeAt(0));return pos?bytes.subarray(...pos):bytes}
function descargar(data,nombre,formato){
 const enlace=document.createElement('a'),url=URL.createObjectURL(new Blob([data],{type:formato}));
 enlace.href=url;enlace.download=nombre;document.body.appendChild(enlace);enlace.click();enlace.remove();setTimeout(()=>URL.revokeObjectURL(url),12000);
}
function mostrar(i){
 actual=(i+obras.length)%obras.length;
 const o=obras[actual],pieza=o.id==='GR01'||o.id==='AL01';
 $('fase').textContent=o.id+' · '+o.ciudad+' · '+o.fase+(o.n?' · '+o.n+' de 11':'');
 $('titulo').textContent=o.titulo;$('resumen').textContent=o.detalle;
 $('medidas').textContent=num(o.ancho)+' × '+num(o.fondo)+' m  /  altura '+num(o.alto)+' m';
 $('descripcion').textContent=pieza?'Huella y paso libre':'Planta, altura y entradas';
 $('apoyo').textContent=o.apoyo;$('detalle').textContent=o.caracter;
 $('zip').textContent=(o.n?'Descargar ':'Guías de ')+o.id+'.zip ↓';
 $('copiar').textContent=o.n?'Copiar encargo':'Copiar revisión';
 $('origen').textContent='Centro X / Y / Z  '+o.xyz.map(v=>format(v,3)).join('  ·  ')+'  /  Giro '+num(o.giro)+'°';
 $('instrucciones').value=o.instrucciones;$('encargo').open=false;
 $('estado').textContent=o.n?'Pasa el ZIP junto con las instrucciones de este encargo.':'En curso. Usa el ZIP para revisar las entradas del modelo actual.';
 $('pasos').replaceChildren();
 for(const [j,v]of o.pasos.entries()){
  let k=(j?'B':'A')+' · '+v.nombre;
  for(const [nom,dato]of [[k+' · ancho',format(v.luz)+' m'],[k+' · desnivel',format(100*v.desnivel,1)+' cm']]){
   const f=document.createElement('div'), t=document.createElement('small'),s=document.createElement('b');
   t.textContent=nom;s.textContent=dato;f.append(t,s);$('pasos').append(f);
  }
 }
 $('selector').value=o.id;
 for(const el of $('menu').querySelectorAll('button'))el.setAttribute('aria-current',el.dataset.id===o.id?'true':'false');
 try{history.replaceState(null,'','#'+o.id)}catch{}
 establecer('isom')
}
function navegar(){let i=obras.findIndex(x=>x.id===location.hash.slice(1));mostrar(i<0?0:i)}
function establecer(tag){
 modo=tag;giro=({isom:-.47,planta:0,frente:0,atras:Math.PI})[tag];incl=({isom:.49,planta:Math.PI/2,frente:.16,atras:.16})[tag];dibujo()
}
function dibujo(){
 const o=obras[actual], cv=$('vista'),ct=cv.getContext('2d'),dpr=Math.max(1,Math.min(3,window.devicePixelRatio||1)),w=cv.clientWidth,h=cv.clientHeight;
 const a=o.ancho*.5,b=o.fondo*.5,h0=o.alto,ext=(o.id==='AL01'||o.id==='GR01'),plano=modo==='planta';
 const base=[[-a,0,-b],[a,0,-b],[a,0,b],[-a,0,b]],vol=base.map(p=>[p[0],h0,p[2]]);
 cv.width=Math.round(w*dpr);cv.height=Math.round(h*dpr);ct.scale(dpr,dpr);ct.lineJoin='round';ct.lineCap='round';
 const c=Math.cos(giro),s=Math.sin(giro),f=Math.cos(incl),d=Math.sin(incl);
 const girar=([x,y,z])=>[x*c+z*s,-(z*c-x*s)*d-y*f];
 let box=[...base,...vol].map(girar),xx=box.map(p=>p[0]),yy=box.map(p=>p[1]),alto=Math.max(...yy)-Math.min(...yy),ancho=Math.max(...xx)-Math.min(...xx);
 let sc=Math.min((w-85)/Math.max(ancho,1),(h-56)/Math.max(alto,1)),shift=(Math.max(...yy)+Math.min(...yy))*.5;
 const P=p=>{const [x,y]=girar(p);return [w*.5+x*sc,h*.5+(y-shift)*sc]};
 function trazo(pts,tinta,relleno=null,ln=1,dash=[]){
  ct.beginPath();ct.moveTo(...pts[0]);for(let q of pts.slice(1))ct.lineTo(...q);
  if(relleno){ct.closePath();ct.fillStyle=relleno;ct.fill()}
  if(tinta){ct.setLineDash(dash);ct.strokeStyle=tinta;ct.lineWidth=ln;ct.stroke();ct.setLineDash([])}
 }
 const linea=(v,...a)=>trazo(v.map(P),...a);
 const [p,t]=o.terreno;
 for(let tri of t){
  const tri3=tri.map(i=>p[i]),x=tri3.reduce((sum,k)=>sum+k[1],0)/3;
  const u=Math.min(1,Math.max(-1,x*1.54));
  const color='rgb('+[218,227,212].map((v,i)=>Math.round(v+[13,7,5][i]*u)).join(',')+')';
  linea(tri3,'#b7c8b366',color,.8)
 }
 const prof=v=>-v[0]*s+v[2]*c;
 const eje=base.map((p,i)=>({i,z:prof(p)+prof(base[(i+1)%4])})).sort((a,b)=>b.z-a.z);
 if(!plano){
  for(const {i,z}of eje){
   const j=(i+1)%4, lado=z>0;
   linea([base[i],base[j],vol[j],vol[i]],lado?'#4f756990':'#184e41',lado?'#c5dece35':'#599e8a24',lado?1:1.55,lado?[4,4]:[7,4])
  }
 }
 if(!ext)linea(base,'#1c5a49','#99bdaa9e',1.8);
 else linea([...base,base[0]],'#2a6153',null,1.65,[6,4]);
 if(!plano)linea(vol,'#194e42','#eff7e956',1.45,[6,3]);
 const colores=['#ad491f','#165b82'],claro=['#f29a58','#6ebad5'];
 const [guia,cara]=o.union;
 const umbral=(v,dist,j=0)=>[v.origen[0]+v.hacia[0]*dist+v.lateral[0]*j,v.origen[1],v.origen[2]+v.hacia[1]*dist+v.lateral[1]*j];
 const ds=(v,x)=>Math.hypot(v[0]-x.origen[0],v[2]-x.origen[2]);
 for(let tr of cara){
  let puntos=tr.map(j=>guia[j]),v=puntos[0],j=ds(v,o.pasos[0])<ds(v,o.pasos[1])?0:1;
  linea(puntos,claro[j],claro[j],.5)
 }
 for(let [i,v]of o.pasos.entries()){
  let ancho=v.luz/2,ini=umbral(v,0,-ancho),fin=umbral(v,0,ancho);
  linea([ini,fin],colores[i],null,3.8);
  if(!ext&&!plano)linea([ini,[ini[0],2.08,ini[2]],[fin[0],2.08,fin[2]],fin],colores[i],claro[i]+'3b',1.5)
 }
 const burbujas=[];
 function marcar(i,v){
  let [x,y]=P(umbral(v,0)),l=P(umbral(v,-1));
  let r=l[0]-x,q=l[1]-y,m=Math.max(Math.hypot(r,q),1e-8);
  let u=x+35*r/m,z=y+35*q/m;
  u=Math.min(w-20,Math.max(u,20));z=Math.min(h-17,Math.max(z,17));
  if(burbujas.some(([a,b])=>Math.hypot(u-a,z-b)<36))u=Math.min(w-21,u+39);
  burbujas.push([u,z]);trazo([[x,y],[u,z]],colores[i],null,1.65);
  ct.beginPath();ct.arc(u,z,12,0,Math.PI*2);ct.fillStyle=colores[i];ct.fill();ct.lineWidth=1.5;ct.strokeStyle='#fffef9';ct.stroke();
  ct.font='700 13px system-ui';ct.textAlign='center';ct.textBaseline='middle';ct.fillStyle='#fffcf5';ct.fillText(i?'B':'A',u,z-.5)
 }
 o.pasos.forEach((v,i)=>marcar(i,v));
 if(w>=440){
  const escala=[5,2,1,.5].find(k=>sc*k<w*.14)||.25;
  trazo([[18,h-20],[18,h-15],[18+escala*sc,h-15],[18+escala*sc,h-20]],'#304f43',null,1.7);
  ct.fillStyle='#304f43';ct.font='bold 11px system-ui';ct.textAlign='left';ct.fillText(num(escala)+' m',18,h-30)
 }
 for(let k of $('vistas').children)k.setAttribute('aria-pressed',String(modo===k.id))
}
const cv=$('vista');
cv.addEventListener('pointerdown',e=>{arranque=[e.clientX,giro];cv.setPointerCapture(e.pointerId)});
cv.addEventListener('pointermove',e=>{if(!arranque)return;modo='libre';giro=arranque[1]+(e.clientX-arranque[0])*.012;dibujo()});
cv.addEventListener('lostpointercapture',()=>arranque=null);
cv.onkeydown=e=>{
 let k=e.key;if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home'].includes(k))return;
 e.preventDefault();if(k==='Home')return establecer('isom');modo='libre';
 giro+=(k==='ArrowLeft'?-.18:k==='ArrowRight'? .18:0);
 incl=Math.min(1.5708,Math.max(.09,incl+(k==='ArrowUp'? .09:k==='ArrowDown'?-.09:0)));dibujo()
};
for(let v of $('vistas').children)v.onclick=()=>establecer(v.id);
let antes='',grupo;
for(let [n,o]of obras.entries()){
 if(antes!==o.fase){
  antes=o.fase;const h=document.createElement('h2');h.className='sm';h.textContent=antes;$('menu').append(h);
  grupo=document.createElement('optgroup');grupo.label=antes;$('selector').append(grupo)
 }
 let q=document.createElement('button');q.dataset.id=o.id;q.onclick=()=>{mostrar(n);if(document.querySelector('main').getBoundingClientRect().top<-10)window.scrollTo(0,0)};
 const id=document.createElement('em'),lugar=document.createElement('div'),c=document.createElement('small');
 id.textContent=o.id;lugar.textContent=o.ciudad;c.textContent=o.titulo;lugar.append(c);q.append(id,lugar);$('menu').append(q);
 const ot=new Option(o.id+' · '+o.ciudad,o.id);grupo.append(ot)
}
$('selector').onchange=e=>mostrar(obras.findIndex(x=>x.id===e.target.value));
$('prev').onclick=()=>mostrar(actual-1);$('next').onclick=()=>mostrar(actual+1);
$('todos').onclick=()=>descargar(contenido(),'Baltic-Reparto.zip','application/zip');
$('tabla').onclick=()=>descargar(contenido(tabla),'Lista-Baltic.csv','text/csv;charset=utf-8');
$('zip').onclick=()=>{const o=obras[actual];descargar(contenido(o.zip),o.id+'.zip','application/zip')};
$('txt').onclick=()=>{const o=obras[actual];descargar(o.instrucciones,'Baltic-'+o.id+'.txt','text/plain;charset=utf-8')};
$('copiar').onclick=async()=>{
 const o=obras[actual];
 try{await navigator.clipboard.writeText(o.instrucciones);$('estado').textContent='Texto de '+o.id+' copiado. Adjunta el ZIP de la misma referencia.'}
 catch{$('encargo').open=true;$('instrucciones').focus();$('instrucciones').select();$('estado').textContent='Texto seleccionado. Usa Copiar o pulsa Ctrl+C.'}
};
window.addEventListener('hashchange',navegar);window.addEventListener('resize',dibujo);navegar();
</script></body></html>'''
