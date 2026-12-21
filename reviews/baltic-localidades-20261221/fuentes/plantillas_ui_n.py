"""Página local del taller de modelos. El archivo individual tiene embebido el ZIP comprobado."""
PAGINA=r'''<!DOCTYPE html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Baltic · 14 plantillas de Blender</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#163732;background:#f7f6f0;font:15px/1.49 system-ui,"Segoe UI",sans-serif}header,footer,.linea,.izq,.ficha,.gira,nav{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
header{background:#183c37;color:white}header .linea{min-height:53px;justify-content:space-between}
.main{width:min(1380px,94%);margin:auto}h1,h2,p{margin:0}h1{font:500 clamp(31px,3.8vw,52px)/1.07 Georgia,serif;letter-spacing:-.7px}h2{font-size:21px;line-height:1.26;max-width:29ch}
header b,small,.ref,.paso,.title{font-weight:680;letter-spacing:1.6px;text-transform:uppercase;font-size:12px}
a{color:#165b48;text-underline-offset:3px}header a{color:white}a:hover{text-decoration-thickness:2px}
button,select{font:inherit;color:inherit;cursor:pointer;background:#fffef9;border-radius:4px;padding:8px 13px;border:1px solid #adbbb3;max-width:100%}button:focus-visible,select:focus-visible,a:focus-visible{outline:3px solid #be763e;outline-offset:3px}
button:hover,select:hover{border-color:#16463c}button[aria-pressed=true]{color:white;background:#225749;border-color:#225749}
.arriba{justify-content:space-between;margin:23px 0 16px}.ref{color:#9e451d;margin-bottom:5px}.gira{gap:6px;max-width:100%}.gira button{width:42px}
.grid{display:grid;grid-template-columns:minmax(0,1fr) clamp(315px,29%,390px);gap:24px;align-items:start}
.visor{position:relative;background:#d7decd;aspect-ratio:1.6;border-radius:5px;overflow:hidden}.visor img{width:100%;display:block}.etiqueta{position:absolute;top:11px;left:11px;background:#fffdf0ed;color:#153f36;padding:6px 9px;border-radius:3px;font-size:13px;font-weight:600;pointer-events:none}
.btn{text-decoration:none;color:white;background:#215b4c;display:inline-flex;justify-content:center;align-items:center;padding:11px 16px;border-radius:4px;font-weight:620}.btn:hover{background:#194139}.sub{color:#5d6e63;font-size:14px}.gira select{min-width:201px}
nav{margin:12px 0 16px;gap:6px}nav button{font-size:14px}nav a{margin-left:auto}
.ficha{justify-content:space-between;font-size:16px;font-weight:600;gap:6px 15px;padding:14px 0;border-bottom:1px solid #c6d1c5}aside{padding:9px 0}
.paso{color:#9e451d}.dim{font-size:21px;font-variant-numeric:tabular-nums;margin:12px 0 13px}small{display:block;color:#507165;margin-bottom:3px;font-size:11px}
.pie{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;line-height:1.55;border-top:1px solid #ccd3c8;padding:12px 0}.pie p{font-variant-numeric:tabular-nums}.pie b{display:block;font-size:17px}
.info{background:#e8eee6;padding:14px;border-left:3px solid #5c8372;border-radius:2px}.guia{font-size:14px;padding-top:12px}.guia b{color:#164d41}
.dl{margin-top:16px;display:grid;gap:9px}.bl{font-weight:650;font-size:14px;text-align:center;padding:4px 0}.bl[hidden]{display:none}
footer{padding:15px 0 22px;justify-content:space-between;border-top:1px solid #c6d1c5;font-size:13px;color:#51665a;margin-top:16px}
.all{margin-top:10px;padding:9px 0}.all button{font-size:13px;border-radius:3px;padding:6px 9px}.todo{margin-top:6px;display:flex;gap:6px;flex-wrap:wrap}.todo button{display:inline-flex;gap:8px;align-items:baseline}.todo span{opacity:.83;font-size:11px;font-variant-numeric:tabular-nums}
[hidden]{display:none!important}.insight{color:#5f6b61}
@media(max-width:900px){.grid{grid-template-columns:1fr;gap:6px}.main{width:92%}.gira{width:100%;flex-wrap:nowrap}.gira select{min-width:0;flex:1}.arriba{margin:14px 0}header .linea{gap:5px 12px;padding:10px 0}header .izq{font-size:13px}.etiqueta{left:6px;top:6px;font-size:11px;padding:4px 7px}nav{gap:5px;margin:9px 0 5px}nav button{font-size:13px;padding:7px 8px}nav a{font-size:13px;margin:4px 3px}.pie{gap:12px}.pie b{font-size:16px}.grid aside{padding-top:10px}.dim{font-size:19px}}
</style>
<body><header><div class="main linea"><b>Baltic &nbsp; / &nbsp; Plantillas</b><div class="izq"><a id="completo" href="#" download="Baltic-Plantillas.zip">Descargar los 14 ZIP</a><a id="csv">Lista CSV</a></div></div></header>
<main class="main">
<div class="arriba linea"><div><p class="ref" id="estado"></p><h1 id="lugar"></h1></div>
<div class="gira"><button id="anterior" aria-label="Anterior">←</button><select id="selector" aria-label="Cambiar de solar"></select><button id="siguiente" aria-label="Siguiente">→</button></div></div>
<div class="grid"><section><div class="visor"><img id="foto" width="1056" height="660" style="height:auto" alt=""><span class="etiqueta" id="vista"></span></div>
<nav id="botones" aria-label="Vistas de la maqueta"><button data-v="0">Barrio</button><button data-v="1">Planta</button><button data-v="2">Acceso A</button><button data-v="3">Acceso B</button><a id="grande" target="_blank" rel="noopener">Ver imagen ↗</a></nav>
<p class="sub" id="nota"></p></section>
<aside><h2 id="titulo"></h2>
<p class="dim" id="dim"></p>
<div class="pie" id="puertas"></div>
<div class="info" id="criterio"></div>
<div class="dl"><a id="kit" class="btn">Descargar encargo</a><a id="blend" class="bl">Solo la plantilla .blend</a></div>
<div class="guia">En Blender 5.1, abre el archivo y trabaja en <b>00 · Modelar aquí</b>. Los fotogramas 1 a 4 activan las cuatro cámaras. El archivo incluye las instrucciones y el encargo en el editor de texto.</div>
<p class="guia insight">La estructura de cobre marca los límites. El jalón mide 1,80 m. El verde señala los pasos y el apoyo. Exporta únicamente lo que hayas modelado.</p>
</aside>
</div>
<section class="all"><p class="title">9 edificios · 2 exteriores · 3 en curso</p><div id="indice" class="todo"></div></section>
<footer><span>Referencias de escala sobre el terreno compilado. Los edificios y árboles próximos se muestran simplificados.</span><span>WRP 85adc5da</span></footer>
</main>
<script>
const corpus=__DATOS__,codigos=Object.keys(corpus),porId=s=>document.getElementById(s),origen=__ARCHIVO__,rangos=__RANGOS__;
function recuperar(s){
 const n=s.length/4*3-(s.endsWith('==')?2:s.endsWith('=')?1:0),b=new Uint8Array(n);
 for(let i=0,base=0;i<s.length;i+=65536){let a=atob(s.slice(i,i+65536));for(let j=0;j<a.length;j++)b[base++]=a.charCodeAt(j)}
 return b
}
const largo=origen?recuperar(origen):null;
const link=(n,t)=>largo?URL.createObjectURL(new Blob([largo.subarray(...rangos[n])],{type:t})):n;
const completo=porId('completo');
if(largo)completo.href=URL.createObjectURL(new Blob([largo],{type:'application/zip'}));else completo.hidden=true;
const csv=porId('csv');csv.href=link('Lista.csv','text/csv');csv.download='Baltic-Encargos.csv';
const lib={},btn=[...document.querySelectorAll('button[data-v]')];
const opt=porId('selector'),todo=porId('indice'),fm=x=>x.toLocaleString('es-ES',{maximumFractionDigits:2});
let ind=0,m=0;
codigos.forEach((k,i)=>{
 const r=corpus[k];opt.add(new Option(k+' · '+r.lugar,k));
 let b=document.createElement('button');b.type='button';b.dataset.ref=k;b.innerHTML='<span>'+k+'</span>'+r.lugar;b.onclick=()=>poner(i);todo.append(b)
});
function imagen(v){
 m=v;let k=codigos[ind],r=corpus[k],d=r.vistas[m];
 lib[d.ruta]??=link(d.ruta,'image/jpeg');
 porId('foto').src=porId('grande').href=lib[d.ruta];
 porId('foto').alt=r.nombre+' · '+d.texto;
 porId('vista').textContent=k+'  /  '+['Barrio','Planta','A · '+r.pasos[0].nombre,'B · '+r.pasos[1].nombre][m];
 porId('nota').textContent=d.texto;
 btn.forEach((b,j)=>b.setAttribute('aria-pressed',String(m===j)))
}
function poner(i){
 ind=(i+codigos.length)%codigos.length;const k=codigos[ind],r=corpus[k];opt.value=k;
 porId('estado').textContent=k+'   /   '+r.fase;
 porId('lugar').textContent=r.lugar;porId('titulo').textContent=r.nombre;
 porId('dim').textContent=r.dim.map(fm).join(' × ')+' m';porId('criterio').textContent=r.uso;
 porId('puertas').innerHTML=r.pasos.map((x,j)=>'<p><small>'+('AB'[j])+' · '+x.nombre+'</small><b>'+fm(x.luz)+' m de ancho</b>'+fm(x.apoyo)+' m de fondo</p>').join('');
 lib[r.ruta]??=link(r.ruta,'application/zip');porId('kit').href=lib[r.ruta];porId('kit').download=k+'.zip';
 porId('kit').textContent='Descargar '+k+' con plantilla y planos';
 if(largo){lib[k]??=link(k,'application/octet-stream');porId('blend').href=lib[k];porId('blend').download=k+'.blend'}else porId('blend').hidden=true;
 [...todo.children].forEach(b=>b.setAttribute('aria-pressed',String(k===b.dataset.ref)));
 if(location.hash!=='#'+k)history.replaceState(null,'','#'+k);
 imagen(m)
}
opt.onchange=()=>poner(codigos.indexOf(opt.value));window.onhashchange=()=>{let i=codigos.indexOf(location.hash.slice(1));if(i>=0)poner(i)};
porId('anterior').onclick=()=>poner(ind-1);porId('siguiente').onclick=()=>poner(ind+1);
btn.forEach((b,j)=>b.onclick=()=>imagen(j));poner(Math.max(0,codigos.indexOf(location.hash.slice(1))));
</script></body></html>'''
