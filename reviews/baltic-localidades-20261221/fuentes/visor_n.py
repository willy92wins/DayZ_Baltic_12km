"""Visor técnico local de altura y cauce. Mismos vértices en perspectiva elevada y a altura del ojo."""
pagina=r'''<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>El Orédezh en relieve · Baltic</title>
<style>
*{box-sizing:border-box}body{font:16px/1.45 system-ui,sans-serif;background:#f4f3ea;color:#19352e;margin:0}header{background:#173932;color:#faf8e9}header>div,main{max-width:1340px;margin:auto;padding:17px 32px}.fila,.herramientas,nav{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
h1{font:500 clamp(31px,4vw,47px)/1.07 Georgia,serif;letter-spacing:-.7px;margin:6px 0 15px}
small,.mono{font-size:12px;letter-spacing:1.55px;font-weight:700;text-transform:uppercase}
p{margin:0 0 13px}nav{justify-content:flex-start;gap:6px}
button{color:#19352e;border-radius:4px;padding:10px 14px;font:600 14px/1.26 system-ui;cursor:pointer;background:transparent;border:1px solid #afbcad}
button[aria-pressed=true]{background:#1b5043;color:white;border-color:#1b5043}button:hover{border-color:#163d34;box-shadow:0 0 0 1px #163d34}
button:focus-visible,canvas:focus-visible{outline:3px solid #d07739;outline-offset:3px}
#vista{height:clamp(345px,51vh,620px);position:relative;margin:14px 0 12px;background:#d7e3dd;border:1px solid #b5c3b4;isolation:isolate}#pers{width:100%;height:100%;display:block;cursor:grab;touch-action:none}#pers:active{cursor:grabbing}.sobre{background:#143932e8;color:#fffdf1;position:absolute;left:15px;top:15px;pointer-events:none;padding:9px 13px;border-radius:3px}#pose{position:absolute;right:13px;bottom:13px;color:#213e35;background:#fdfbf1e8;padding:5px 9px;font:12px/1.3 Consolas,monospace;pointer-events:none}#aviso{position:absolute;inset:30% 10%;background:#fffaf0;margin:auto;padding:24px;max-width:460px;height:max-content}#nota{display:grid;grid-template-columns:1fr minmax(210px,auto);gap:38px;align-items:center;padding:16px 0 4px;margin-top:12px;border-top:1px solid #bfcbc1}#texto{max-width:770px;font-size:17px}#paso{display:block;color:#12534a;font-size:20px;margin-top:5px}#margen{padding-left:20px;border-left:3px solid #b36a32}footer{font-size:13px;color:#455f57;margin:14px 0}
a{color:inherit;text-underline-offset:4px}.oc{position:absolute;left:6px;bottom:5px;max-width:60%;padding:5px 10px;background:#fff9dddc;font-size:12px}
@media(max-width:750px){header>div,main{padding:14px 16px}.mono,small{font-size:11px}h1{margin-bottom:10px}button{font-size:13px;padding:8px 10px}#vista{margin:12px 0;height:clamp(260px,42vh,445px)}#nota{display:flex;flex-direction:column;align-items:stretch;gap:4px}#texto{font-size:15px}#pose{font-size:10px}.sobre{top:9px;left:9px}.fila{gap:4px}.herramientas{gap:8px}.oc{max-width:95%;bottom:36px}}
</style>
<header><div class="fila"><small>Baltic &nbsp; / &nbsp; L2648 &nbsp; · &nbsp; Síverski</small><span class="mono">Relieve 3D &nbsp; · &nbsp; FIRMA_MUNDO</span></div></header>
<main><div class="fila"><h1>Las orillas del Orédezh</h1><a id="foto" hidden>Fotografía en DayZ ↗</a>VOLVER_AL_PERFIL</div>
<nav id="puntos" aria-label="Puntos de observación"></nav>
<div id="vista">
 <canvas id="pers" tabindex="0" aria-label="Relieve del río. Arrastra para girar, usa la rueda para acercarte o pulsa las flechas."></canvas>
 <span class="sobre mono" id="momento"></span><span id="pose"></span>
 <span id="aviso" hidden>Este navegador no ha podido activar el visor WebGL 2. En la carpeta del atlas puedes consultar las plantas y perfiles en Orilla.html.</span>
</div>
<div class="herramientas"><nav aria-label="Estado"><button id="anterior">Antes</button><button id="ahora">Ahora</button></nav>
<nav aria-label="Cámara"><button id="orilla">A pie</button><button id="elevar">Vista elevada</button><button id="reset">Restablecer</button></nav>
<nav aria-label="Capas"><button id="agua">Agua</button><button id="caras">Aristas</button></nav></div>
<div id="nota"><p id="texto" aria-live="polite"></p><div id="margen"><small>Anchura a 18 cm de profundidad</small><b id="paso"></b></div></div>
<footer>Arrastra o usa las flechas para girar. Con la rueda o las teclas + y − puedes cambiar la distancia en la vista elevada. La vista a pie sitúa el ojo a 1,55 m del terreno actual. Ambas revisiones se comparan desde el mismo lugar. El ancho se mide a lo largo del paso entre dos referencias fijas en cada zona.<br>Vista de estudio del terreno compilado, el agua y la grava. Se han omitido construcciones, árboles y texturas del juego. En la vista anterior puede quedar tierra delante de la cámara donde se han rebajado las crestas.</footer>
</main><script>
"use strict";
const d=DATOS_DEL_RIO,el=x=>document.getElementById(x),c=el('pers'),gl=c.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:true});
const vert=`#version 300 es
precision highp float;
layout(location=0) in vec3 point;
out vec3 local;
out vec3 edge;
uniform vec3 eye,front,rightv,upv;
uniform vec2 focal;
void main(){
 local=point;vec3 p=point-eye;float z=dot(p,front);
 gl_Position=vec4(vec2(dot(p,rightv),dot(p,upv))*focal,z*1.0010005-.16008,z);
 int i=gl_VertexID%3;
 edge=i==0?vec3(1.,0.,0.):i==1?vec3(0.,1.,0.):vec3(0.,0.,1.);
}`;
const frag=`#version 300 es
precision highp float;
in vec3 local,edge;
uniform int capa;
uniform bool facetas;
uniform vec3 eye;
out vec4 C;
float hash(vec2 p){vec3 z=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));z+=dot(z,z.yzx+19.19);return fract((z.x+z.y)*z.z);}
float ruido(vec2 p){vec2 b=floor(p);vec2 q=fract(p);q=q*q*(3.-2.*q);return mix(mix(hash(b),hash(b+vec2(1,0)),q.x),mix(hash(b+vec2(0,1)),hash(b+vec2(1,1)),q.x),q.y);}
void main(){
 vec3 N=normalize(cross(dFdx(local),dFdy(local)));if(N.y<0.)N=-N;
 vec3 dir=normalize(eye-local);
 vec3 fondo=vec3(.855,.892,.866);
 float dist=length(eye.xz-local.xz);
 float recorte=min(min(local.x+150.,156.-local.x),min(local.z+126.,114.-local.z));
 float polvo=ruido(local.xz*.78)*.65+ruido(local.xz*4.3)*.35;
 float y=local.y;
 vec3 col;float alf=1.;
 if(capa==2){
  float brillo=.05+.23*pow(1.-clamp(dir.y,0.,1.),3.);
  vec2 u=local.xz;
  float trama=ruido(vec2(u.x+u.y*.41,u.y-u.x*.41)*vec2(.95,5.));
  col=mix(vec3(.108,.403,.437),fondo,brillo)+.09*(trama-.5);
  alf=.70+brillo*.5;
 }else{
  vec3 seco=mix(vec3(.66,.62,.44),vec3(.42,.52,.345),smoothstep(.0,.48,y));
  seco=mix(seco,vec3(.31,.426,.31),smoothstep(.54,2.0,y));
  if(capa==1)seco=vec3(.656,.576,.435);
  col=mix(vec3(.254,.329,.285),seco,smoothstep(-1.06,.04,y));
  float delta=dot(N,normalize(vec3(-.5,.74,.54)));
  col=col*(.76+.31*delta)+.076*(polvo-.5);
  float tr=1.-smoothstep(.002,.003+fwidth(y),abs(fract(y*2.+.5)-.5)*.5);
  if(facetas)col=mix(col,vec3(.97,.84,.57),tr*.41);
 }
 vec3 p=smoothstep(vec3(.05),vec3(1.09),edge/max(fwidth(edge),vec3(.000001)));
 if(facetas)col=mix(vec3(.075,.195,.16),col,.33+.67*min(min(p.x,p.y),p.z));
 float lejos=max(smoothstep(78.,140.,dist),1.-smoothstep(3.,29.,recorte));
 C=vec4(mix(col,fondo,lejos),alf);
}`;
let zona=0,era='actual',elevada=true,agua=true,caras=false,angulo,inc,radio,eye,centro,px,py,mov=false;
const fmt=(n,j=2)=>n.toLocaleString('es-ES',{minimumFractionDigits:j,maximumFractionDigits:j,useGrouping:false});
const activa=(id,s)=>el(id).setAttribute('aria-pressed',String(!!s));
let prog,loc={},geo={};
function iniciar(){
 if(!gl){el('aviso').hidden=false;return}
 prog=gl.createProgram();
 for(let [tipo,s] of [[gl.VERTEX_SHADER,vert],[gl.FRAGMENT_SHADER,frag]]){
  let a=gl.createShader(tipo);gl.shaderSource(a,s);gl.compileShader(a);
  if(!gl.getShaderParameter(a,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(a));
  gl.attachShader(prog,a)
 }
 gl.linkProgram(prog);
 if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(prog));
 gl.useProgram(prog);for(let n of ['eye','front','rightv','upv','capa','focal','facetas'])loc[n]=gl.getUniformLocation(prog,n);
 gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
 gl.clearColor(.855,.892,.866,1.);gl.enableVertexAttribArray(0)
 for(let [id,str] of Object.entries(d.geo)){
  const a=Uint8Array.from(atob(str),ch=>ch.charCodeAt(0)),q=new Float32Array(a.buffer),buf=gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,q,gl.STATIC_DRAW);geo[id]=[buf,q.length/3]
 }
}
function colocar(){
 let v=d.zonas[zona];
 if(elevada){
  angulo=[2.32,-.82,-.24,-.35,1.08,-.58][zona];inc=zona===1?-.77:-1.04;
  radio=Math.max(14.,v.ancho*(zona===1?.93:.79));centro=v.centro.slice();
 }else{
  eye=v.cam.slice();let [x,y,z]=v.foco.map((a,i)=>a-eye[i]);angulo=Math.atan2(x,z);inc=Math.atan2(y,Math.hypot(x,z))
 }
 pintar()
}
function pintar(){
 let v=d.zonas[zona];
 for(let i=0;i<d.zonas.length;i++)activa('v'+i,i===zona);
 activa('anterior',era==='antes');activa('ahora',era==='actual');activa('elevar',elevada);activa('orilla',!elevada);activa('agua',agua);activa('caras',caras);
 el('momento').textContent=(era==='antes'?'Antes':'Ahora')+'  ·  '+v.nombre;
 el('texto').textContent=v.nota;
 let foto=el('foto');foto.hidden=!/^#V7[4-8]$/.test(location.hash)||!/^V7[4-8]$/.test(v.id);
 if(!foto.hidden){foto.href='Galeria.html#'+v.id;foto.textContent='Ver '+v.id+' en DayZ ↗'}
 let anchura=v.paso[era==='antes'?0:1];
 el('paso').textContent=anchura==null?'Paso interrumpido':fmt(anchura)+' m';
 let dir=[Math.sin(angulo)*Math.cos(inc),Math.sin(inc),Math.cos(angulo)*Math.cos(inc)];
 let derecha=[Math.cos(angulo),0,-Math.sin(angulo)],arriba=[-Math.sin(inc)*Math.sin(angulo),Math.cos(inc),-Math.sin(inc)*Math.cos(angulo)];
 if(elevada)eye=centro.map((x,i)=>x-radio*dir[i]);
 el('pose').textContent=(elevada?'Centro':v.id)+'  ·  X '+fmt(d.centro[0]+(elevada?centro:eye)[0],1)+' / Z '+fmt(d.centro[2]+(elevada?centro:eye)[2],1);
 if(!gl||!prog)return;
 let s=Math.min(devicePixelRatio||1,2),w=Math.round(c.clientWidth*s),h=Math.round(c.clientHeight*s);
 if(c.width!==w||c.height!==h){c.width=w;c.height=h}
 gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 let f=(elevada?1.54:2.03)*Math.min(1,w/h);
 gl.uniform2f(loc.focal,f*h/w,f);gl.uniform3fv(loc.eye,eye);gl.uniform3fv(loc.front,dir);gl.uniform3fv(loc.rightv,derecha);gl.uniform3fv(loc.upv,arriba);
 gl.uniform1i(loc.facetas,caras?1:0);
 d.caras[era].forEach((id,i)=>{
  if(i===2&&!agua)return;
  let [buf,n]=geo[id];gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.vertexAttribPointer(0,3,gl.FLOAT,false,0,0);
  if(i===2)gl.enable(gl.BLEND);
  gl.uniform1i(loc.capa,i);gl.drawArrays(gl.TRIANGLES,0,n);
  if(i===2)gl.disable(gl.BLEND)
 })
}
function girar(x,y){
 angulo+=x;inc=Math.min(elevada?-.18:.5,Math.max(-1.535,inc+y));pintar()
}
function zoom(x){if(elevada){radio=Math.min(97,Math.max(7,radio*Math.exp(x)));pintar()}}
for(let [i,v]of d.zonas.entries()){
 let b=document.createElement('button');b.id='v'+i;b.textContent=v.nombre;
 b.onclick=()=>{zona=i;colocar()};el('puntos').append(b)
}
el('elevar').onclick=()=>{elevada=true;colocar()};
el('orilla').onclick=()=>{elevada=false;colocar()};
el('agua').onclick=()=>{agua=!agua;pintar()};
el('caras').onclick=()=>{caras=!caras;pintar()};
el('anterior').onclick=()=>{era='antes';pintar()};
el('ahora').onclick=()=>{era='actual';pintar()};
el('reset').onclick=()=>{era='actual';agua=true;caras=false;colocar()};
c.onpointerdown=e=>{c.setPointerCapture(e.pointerId);mov=e.pointerId;px=e.clientX;py=e.clientY};
c.onpointermove=e=>{if(mov!==e.pointerId)return;girar((px-e.clientX)*.006,(e.clientY-py)*.005);px=e.clientX;py=e.clientY};
c.onlostpointercapture=()=>{mov=false};
c.addEventListener('wheel',e=>{if(elevada){e.preventDefault();zoom(Math.sign(e.deltaY)*.105)}},{passive:false});
c.onkeydown=e=>{
 let t={ArrowUp:[0,.06],ArrowDown:[0,-.06],ArrowRight:[.08,0],ArrowLeft:[-.08,0]}[e.key];
 if(t){e.preventDefault();girar(...t)}
 if(e.key==='+'||e.key==='=')zoom(-.13);if(e.key==='-')zoom(.13)
};
function desdeGaleria(){
 let j=d.zonas.findIndex(v=>v.id===location.hash.slice(1));
 if(j>=0){zona=j;elevada=false;era='actual';agua=true;caras=false}
 colocar()
}
try{iniciar();desdeGaleria();window.addEventListener('hashchange',desdeGaleria);window.addEventListener('resize',pintar)}catch(e){el('aviso').hidden=false;throw e}
</script></html>'''
