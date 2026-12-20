"use strict";
const obtener=id=>document.getElementById(id);
const lista=JSON.parse(obtener('datos').textContent);
const filas=[...document.querySelectorAll('.grid button')];
const mapaBotones=[...document.querySelectorAll('.relieve button,.leyenda button')];
const ventana=obtener('zoom');
let i=0,v=0;
const dig=n=>String(n).padStart(2,'0');
const poner=(id,valor)=>obtener(id).textContent=valor;
function foto(n,plano=false){
 const ficha=lista[i],tomas=ficha.fotos;
 if(!plano)v=(n+tomas.length)%tomas.length;
 const r=plano?{archivo:ficha.plano,titulo:ficha.pueblo+' · Acceso',tipo:'Croquis',mapa:ficha.fotos[0].mapa}:tomas[v];
 obtener('plano').setAttribute('aria-pressed',String(plano));
 poner('plano',plano?'Volver a la foto ↙':'Croquis de acceso ↗');
 for(const id of ['vista','grande']){
  const imagen=obtener(id);
  imagen.src=r.archivo;imagen.alt=r.titulo+' · '+r.tipo;
 }
 obtener('etiqueta').classList.toggle('previa',!plano&&!r.esta_version);
 poner('etiqueta',dig(i+1)+' / '+r.tipo);
 poner('titulo-grande',ficha.pueblo+' · '+r.tipo);
 poner('caption',plano?'Los trazos naranjas son los pasos revisados y el punto verde oscuro marca el oficio. Cuadrícula de 2 m. El plano solo muestra los obstáculos cercanos.':r.titulo+' · '+r.mapa.slice(0,8));
 poner('original',plano?'Descargar croquis ↓':'Descargar original ↓');
 obtener('original').href=r.archivo;
 obtener('original').download=r.archivo.split('/').pop();
 [...obtener('cambiar').children].forEach((el,k)=>el.setAttribute('aria-pressed',String(!plano&&k===v)));
}
function ver(n,tope=true){
 i=(n+lista.length)%lista.length;
 const f=lista[i];
 poner('numero',dig(i+1)+' / '+lista.length);
 poner('zona',f.zona);poner('lugar',f.pueblo);
 poner('titulo',f.titulo);poner('text',f.texto);
 poner('tip',f.punto);
 poner('long',f.metros.toLocaleString('es-ES',{maximumFractionDigits:1})+' m');
 poner('vias',f.pasos);
 obtener('cambiar').replaceChildren(...f.fotos.map((r,j)=>{
  let b=document.createElement('button');b.textContent=r.tipo;if(!r.esta_version)b.classList.add('anterior');b.onclick=()=>foto(j);return b;
 }));
 filas.forEach((b,j)=>b.setAttribute('aria-current',String(i===j)));
 mapaBotones.forEach((b,j)=>b.setAttribute('aria-current',String(i===j%lista.length)));
 poner('ficha',f.pueblo+' · X '+f.xz[0].toFixed(1).replace('.',',')+' · Z '+f.xz[1].toFixed(1).replace('.',','));
 foto(0);
 if(tope&&!ventana.open)window.scrollTo(0,0);
}
function foco(){ventana.showModal()}
mapaBotones.forEach((b,j)=>b.onclick=()=>ver(j%lista.length));
filas.forEach((b,j)=>b.onclick=()=>ver(j));
for(const [id,x] of [['atras',-1],['avanza',1],['anterior',-1],['siguiente',1]])obtener(id).onclick=()=>ver(i+x);
const mapa=()=>foto(v,obtener('plano').getAttribute('aria-pressed')!=='true');
obtener('plano').onclick=mapa;
obtener('otra').onclick=()=>foto(obtener('plano').getAttribute('aria-pressed')==='true'?v:v+1);
obtener('cerrar').onclick=obtener('grande').onclick=()=>ventana.close();
obtener('abrir').onclick=foco;
document.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey)return;
 if(e.key==='ArrowRight')ver(i+1);
 else if(e.key==='ArrowLeft')ver(i-1);
 else if(e.key.toLowerCase()==='a')foto(v===0?lista[i].fotos.findIndex(t=>t.tipo==='Antes'):0);
 else if(e.key.toLowerCase()==='v')obtener('otra').click();
 else if(e.key.toLowerCase()==='m')mapa();
 else if(e.key.toLowerCase()==='f')ventana.open?ventana.close():foco();
 else return;
 e.preventDefault();
});
let inicial=Number(location.hash.replace(/^#lugar-/,''));
ver(inicial>0&&inicial<=lista.length?inicial-1:0,false);
