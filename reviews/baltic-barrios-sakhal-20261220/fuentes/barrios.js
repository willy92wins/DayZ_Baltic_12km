"use strict";
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const byId=id=>album.find(v=>v.id===id);
const num=n=>n.toLocaleString("es-ES",{maximumFractionDigits:1,minimumFractionDigits:1});
let actual=byId(favorita),modo="foto",foco=actual,filtrada=album;
const casa=(v,letra)=>v.casas.find(c=>c.letra===letra);
const asset=(v,m)=>m==="foto"?v.foto:m==="calle"?v.plano:"Planos/"+(casa(v,m).traza||casa(v,m).tipo)+".svg";
const nombre=(v,m)=>v.lugar+" · "+(m==="foto"?"Vista "+v.orden:m==="calle"?"Barrio":"Casa "+m);
function ubicar(node,p){
 node.style.left=(p[0]/12288*100)+"%";
 node.style.top=(100-p[1]/12288*100)+"%";
}
function activar(v,m="foto"){
 actual=v;modo=m;
 const esFoto=m==="foto",barrio=m==="calle",c=casa(v,esFoto||barrio?v.toma:m);
 $("#imagen").src=asset(v,m);
 $("#imagen").alt=nombre(v,m);
 $("#imagen").classList.toggle("plano",!esFoto);
 $("#nombre").textContent=v.lugar;
 $("#tema").textContent=v.tema+"   /   "+v.orden;
 $("#cuenta").textContent=v.orden+" / "+album.length;
 $("#imagen").classList.toggle("interior",!esFoto&&!barrio);
 $("#pie").textContent=esFoto?v.texto:barrio?"La cámara lleva el número de la foto. El trazo de puntos une cada entrada con la calle. Elige una casa para ver la planta baja.":(c.traza?"La línea azul sigue al jugador. La verde indica el recorrido previsto. La zona ocre marca el giro de cada puerta.":"La línea verde muestra el paso calculado. El gris marca el mobiliario y el ocre, el giro de las puertas.")+" Cada cuadrícula mide un metro.";
 $("#sitio").value=v.id;
 $("#original").href=asset(v,m);
 $("#coordenadas").textContent="X "+num(c.xy[0])+" · Z "+num(c.xy[1]);
 ubicar($("#localizar span"),c.xy);
 const fijo=document.createElement("div");fijo.className="datos";
 const key=(a,b)=>{const fila=document.createElement("div"),i=document.createElement("span"),k=document.createElement("strong");i.textContent=a;k.textContent=b;fila.append(i,k);fijo.append(fila)};
 if(barrio){
  for(const x of v.casas)key(x.letra+" · "+x.origen,x.puertas+" puertas");
 }else{
  key("Casa "+c.letra,c.origen+" · "+c.sigla);
  key("Desde la vía",num(c.distancia)+" m");
  key("Puertas de paso",String(c.puertas));
  if(!esFoto){
   key("Orden de cruce",c.orden.join(" → "));
   key("Margen desde el eje",c.margen+" cm");
   key("Comprobación",c.estado);if(c.traza)key("Distancia a pie",num(c.metros)+" m");
  }
 }
 $("#ficha").replaceChildren(fijo);
 const botones=[["foto","Foto"],["calle","Barrio"],...v.casas.map(c=>[c.letra,c.letra])];
 $("#modos").replaceChildren(...botones.map(([id,n])=>{
  const b=document.createElement("button");b.type="button";b.dataset.vista=id;
  b.textContent=n;
  if(id.length===1){const obj=casa(v,id);b.className=obj.tipo[0];b.title="Planta de la casa "+n+" · "+obj.origen;b.setAttribute("aria-label",b.title)}
  b.setAttribute("aria-pressed",String(id===m));
  b.onclick=()=>{activar(v,id);$('#modos [aria-pressed="true"]').focus({preventScroll:true})};
  return b;
 }));
}
function ir(v,m="foto"){activar(v,m);$("#visita").scrollIntoView();$("#grande").focus({preventScroll:true})}
function siguiente(v,delta,grupo=album){return grupo[(grupo.indexOf(v)+delta+grupo.length)%grupo.length]}
function modal(v,m){
 foco=v;
 const win=$("#amplia"),img=$("#amedia img");
 img.src=asset(v,m);img.alt=nombre(v,m);
 $("#amplia strong").textContent=img.alt;
 $("#amplia a").href=img.src;
 all("[data-flecha]").forEach(b=>b.hidden=m!=="foto");
 if(!win.open)win.showModal();
}
const ampliar=$("#amplia");
function pasar(n){
 const datos=filtrada.includes(foco)?filtrada:album;
 modal(siguiente(foco,n,datos),"foto");
}
$("#sitio").onchange=e=>activar(byId(e.target.value));
$("#grande").onclick=()=>modal(actual,modo);
for(const b of all("[data-paso]"))b.onclick=()=>activar(siguiente(actual,Number(b.dataset.paso)));
for(const b of all("[data-flecha]"))b.onclick=()=>pasar(Number(b.dataset.flecha));
for(const b of all("[data-cerrar]"))b.onclick=()=>b.closest("dialog").close();
for(const b of all("[data-ver]"))b.onclick=()=>ir(byId(b.dataset.ver),"calle");
for(const b of all("[data-casa]"))b.onclick=()=>ir(album.find(v=>v.casas.some(c=>c.ref===b.dataset.casa)),b.dataset.casa.slice(-1));
for(const a of all("figure a"))a.onclick=e=>{
 if(e.ctrlKey||e.shiftKey||e.metaKey)return;
 e.preventDefault();modal(byId(a.closest("figure").dataset.id),"foto");
};
document.addEventListener("keydown",e=>{
 if(e.key!=="ArrowLeft"&&e.key!=="ArrowRight")return;
 if(ampliar.open&&!$("#amplia [data-flecha]").hidden)pasar(e.key==="ArrowLeft"?-1:1);
});
const normal=s=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().trim();
function filtro(){
 const t=normal($("#busca").value),tema=$("#filtro").value;
 filtrada=album.filter(v=>(!tema||v.tema===tema)&&normal(v.lugar+" "+v.tema+" "+v.id).includes(t));
 for(const card of all("figure"))card.hidden=!filtrada.includes(byId(card.dataset.id));
 $("#resultado").textContent=filtrada.length?filtrada.length+" de "+album.length+" fotos":"No hay fotos para esa búsqueda.";
 $("#limpia").hidden=!t&&!tema;
}
$("#busca").oninput=filtro;$("#filtro").onchange=filtro;
$("#limpia").onclick=()=>{$("#busca").value=$("#filtro").value="";filtro()};
const locs=new Map(album.map(v=>[v.zona,v]));
for(const loc of locs.keys()){
 const v=album.find(x=>x.zona===loc),b=document.createElement("button");
 b.title=v.lugar;b.setAttribute("aria-label",b.title);b.dataset.zona=loc;
 b.onmouseenter=b.onfocus=()=>$("#ubicacion").textContent=v.lugar;
 b.onclick=()=>{
  const usar=a=>{$("#mapa").close();ir(a)};
  const radio=25*12288/$("#globo").getBoundingClientRect().width;
  const cerca=[...locs.keys()].map(z=>album.find(a=>a.zona===z)).filter(a=>Math.hypot(a.posicion[0]-v.posicion[0],a.posicion[1]-v.posicion[1])<radio);
  if(cerca.length===1){usar(v);return}
  const opciones=$("#cercanas");
  opciones.replaceChildren(...cerca.map(a=>{
   const item=document.createElement("button");item.type="button";item.textContent=a.lugar;
   item.onclick=()=>usar(a);item.dataset.lugar=a.zona;return item;
  }));
  opciones.hidden=false;
  $("#ubicacion").textContent="Elige entre estos puntos cercanos";
  opciones.querySelector("button").focus();
 };
 ubicar(b,v.posicion);$("#globo").append(b);
}
$("#localizar").onclick=$("#situar").onclick=()=>{
 $("#cercanas").hidden=true;
 $("#ubicacion").textContent=actual.lugar;
 all("#globo button").forEach(b=>b.classList.toggle("actual",b.dataset.zona===actual.zona));
 $("#mapa").showModal();
};
activar(actual);
filtro();
