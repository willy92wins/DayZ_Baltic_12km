"""Maqueta local del barrio. WebGL 2 sin dependencias externas."""
PAGINA=r'''<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Baltic · El solar y su barrio</title>
<style>
*{box-sizing:border-box}html{font:15px/1.5 system-ui,Segoe UI,sans-serif;color:#173733;background:#f6f5ee}body,h1,h2,p{margin:0}a{color:inherit;text-underline-offset:3px}a:hover{color:#ab5428}header{color:#faf9ef;background:#183c38}.base{width:min(1360px,100%);margin:auto;padding:14px clamp(14px,3vw,48px)}
header .base,.row,.tray,.actions,nav,.items{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}header nav{gap:20px;font-size:14px;color:#d0e4d8}header a:hover{color:white}header b{letter-spacing:.14em;font-size:13px}h1{font-size:clamp(23px,2.4vw,36px);line-height:1.13;letter-spacing:-.03em;font-weight:680}
#sub{font-size:11px;color:#5a7268;text-transform:uppercase;letter-spacing:.1em;margin-bottom:5px;font-weight:640}.row{margin:7px 0 17px}.grid{display:grid;grid-template-columns: minmax(0,1fr) clamp(248px,24vw,310px);gap:20px}
.view{position:relative;background:#e4e6d9;border:1px solid #c6cec3;overflow:hidden;border-radius:4px}canvas{display:block;width:100%;height:clamp(430px,62vh,735px);touch-action:none;cursor:grab}canvas:active{cursor:grabbing}button,select{font:inherit;font-weight:550;color:inherit;background:#fcfbf6;border:1px solid #bdccc3;cursor:pointer;padding:7px 11px;border-radius:5px}button:hover,select:hover{border-color:#356659}button[aria-pressed=true]{background:#205a4b;color:white;border-color:#205a4b}button:focus-visible,canvas:focus-visible,a:focus-visible,select:focus-visible{outline:3px solid #c77542;outline-offset:-3px}
#choose{max-width:100%;min-width:215px}aside{padding:16px 0}#title{font-weight:680;font-size:23px;line-height:1.16;letter-spacing:-.02em;color:#994524}h2{font-size:18px;line-height:1.2}#space{font-size:16px;font-weight:600;margin:8px 0 14px}small,.hint{color:#48635b;line-height:1.48;font-size:13px}.rules{padding-top:10px;border-top:1px solid #ced6c9;margin-top:14px}#expl{margin-top:7px}#gate{display:grid;grid-template-columns:1fr 1fr;gap:7px;margin:12px 0 8px}#gate button{text-align:left;padding:9px;font-size:13px}#gate b{display:block;font-size:16px}#card{display:block;margin:13px 0 6px;text-align:center;padding:11px 8px;background:#1f574b;color:#fff;text-decoration:none;font-weight:620;border-radius:4px}#card:hover{background:#356e5e}.actions{justify-content:flex-start;gap:6px;padding:10px 0}.actions button{font-size:13px}.items{justify-content:flex-start;gap:9px 16px;font-size:13px;margin:2px 0 13px}.items span:before{content:'';display:inline-block;width:11px;height:11px;margin-right:6px;background:var(--t);vertical-align:-1px;border-radius:2px}footer{margin-top:16px;padding:12px 0;display:flex;gap:12px;justify-content:space-between;align-items:baseline;color:#5d7169;font-size:12px;border-top:1px solid #cdd7cd}
#compass,#version,#bars,#zoom,#err{position:absolute;background:#fffef8e6;border-radius:4px}#compass{top:12px;right:12px;width:54px;height:54px;pointer-events:none;border-radius:50%}#needle{transform-origin:27px 27px}#version{top:14px;left:14px;font-size:12px;font-weight:630;letter-spacing:.04em;padding:6px 10px}#bars{bottom:13px;left:14px;padding:4px 9px 6px;font-size:11px;text-align:center}#ruler{height:5px;border:1px solid currentColor;border-top:none;display:block}#zoom{bottom:13px;right:14px}#zoom button{font-size:20px;padding:2px 11px;background:transparent;border:0}
#err{top:30%;left:10%;width:80%;background:#faf8ed;line-height:1.5;padding:30px}
#mark{color:#5d746e;font-variant-numeric:tabular-nums}#levels{line-height:1.6}#jump{display:flex;gap:6px;max-width:100%}#jump button{width:36px;padding:7px}
@media(max-width:850px){.grid{grid-template-columns:1fr;gap:4px}aside{padding:7px 0}#choose{min-width:0;flex:1}#jump{width:100%}button,select{font-size:14px}header b{font-size:12px}header nav{gap:17px;font-size:13px}.row{margin:2px 0 12px}canvas{height:clamp(310px,53vh,520px)}.actions{padding:8px 0;gap:5px}.actions button{padding:7px 9px}.base{padding-top:11px}.items{font-size:12px;gap:5px 13px}.grid{gap:2px}.view{border-radius:2px}#version{font-size:11px;max-width:73%}#title{font-size:21px}}
</style>
<body><header><div class="base"><b>BALTIC &nbsp; / &nbsp; IMPLANTACIÓN</b><nav><a id="map" href="Mapa.html">Mapa</a><a href="Pendientes.html">Encargos</a><a id="profile" href="Encaje.html">Perfiles</a></nav></div></header>
<main class="base">
<div class="row"><div><p id="sub"></p><h1 id="city"></h1></div><div id="jump"><button id="prev" aria-label="Anterior">←</button><select id="choose" aria-label="Selecciona un entorno"></select><button id="next" aria-label="Siguiente">→</button></div></div>
<div class="grid"><section><div class="view">
<canvas id="cv" tabindex="0" aria-label="Maqueta del solar y los edificios próximos. Arrastra para girar, usa la rueda para acercarte. También puedes usar las flechas y los signos más y menos."></canvas>
<span id="version" aria-live="polite"></span>
<svg id="compass" viewBox="0 0 54 54" aria-label="Norte"><g id="needle"><text y="13" x="27" text-anchor="middle" fill="#162f2b" font-size="12" font-weight="700">N</text><path d="M27 16 L32 28 L22 28Z" fill="#b5502a"/><path d="M27 41 L22 28 L32 28Z" fill="#9eafa3"/></g></svg>
<div id="bars"><span id="scale"></span><i id="ruler"></i></div>
<div id="zoom"><button id="sm" aria-label="Alejar">−</button><button id="bg" aria-label="Acercar">+</button></div>
<div id="err" hidden>Este visor necesita WebGL 2. Puedes consultar la ubicación en el mapa y las medidas en Perfiles.</div>
</div>
<div class="tray"><nav class="actions"><button id="tres">Barrio</button><button id="top">Planta</button><button id="face">Frente</button><button id="back">Reverso</button></nav>
<nav class="actions"><button id="limit">Volumen</button><button id="trees">Vegetación</button><button id="reset">Restablecer</button></nav></div>
<div class="items"><span style="--t:#c66436">Solar del encargo</span><span style="--t:#148675">Accesos</span><span style="--t:#ada796">Entorno</span><span style="--t:#67886d">Arbolado</span></div>
</section>
<aside><h2 id="title"></h2><p id="space"></p>
<p class="hint" id="expl"></p><div class="rules"><b>Las dos entradas</b><div id="gate"></div><small>Pulsa una entrada para verla de frente. La medida indica el ancho reservado para el paso.</small></div>
<div class="rules" id="levels"></div>
<a id="card" href="Taller.html">Abrir el encargo y su ZIP ↗</a><p class="hint" id="mark"></p></aside>
</div>
<footer><span>Maqueta de proyecto. El relieve, las posiciones y las alturas proceden del mapa. Los prismas y las copas simplifican las formas. Los colores identifican usos.</span><span id="sig"></span></footer>
</main><script>
const data=DATOS_DE_ENTORNOS;
const $=s=>document.getElementById(s), cv=$('cv'),gl=cv.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:true});
const names=Object.keys(data.zonas), toM=(u,q=2)=>u.toLocaleString('es-ES',{maximumFractionDigits:q,useGrouping:false});
let zone,act=0,mode='tres',model=true,trees=true,yaw,pitch,half,pan,indices=[],tx,readFbo,depth,program,baseProgram,geoBuffer;
const basis=`
uniform vec3 center,forward,hor,up;
uniform vec2 extent;
vec3 project(vec3 p){
 vec3 v=p-center;
 return vec3(dot(v,hor)/extent.x,dot(v,up)/extent.y,dot(v,forward)/230.);
}`;
const sun=`
vec3 toSun(vec3 pos){
 vec3 l=normalize(vec3(.48,-.88,.41));
 vec3 r=normalize(vec3(l.z,0.,-l.x));
 vec3 t=cross(l,r);
 return vec3(dot(pos,r)/135.,dot(pos,t)/135.,dot(pos,l)/205.);
}`;
const vert=`#version 300 es
precision highp float;
layout(location=0)in vec3 P;
layout(location=1)in vec3 kd;
out vec3 local,paint;
`+basis+`
void main(){
 local=P;paint=kd;
 gl_Position=vec4(project(P),1.);
}`;
const frag=`#version 300 es
precision highp float;
in vec3 local,paint;
out vec4 outColor;
uniform sampler2D board,shade;
uniform int layer;
`+sun+`
float hash(vec2 p){
 vec3 t=fract(vec3(p.xyx)*vec3(.113,.1173,.109));t+=dot(t,t.zxy+31.14);
 return fract((t.x+t.y)*t.z);
}
void main(){
 vec3 N=-normalize(cross(dFdx(local),dFdy(local)));
 float diff=dot(N,normalize(vec3(-.48,.88,-.41)));
 vec3 m=.5+.5*toSun(local);
 float shadow=0.;
 if(diff>0.)for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){
  float t=texture(shade,m.xy+vec2(float(x),float(y))/2048.).r;
  shadow+=step(m.z-.0005-.00055*(1.-diff),t)/9.;
 }
 vec3 p=paint;
 if(layer==0){
   p=texture(board,local.xz/192.+.5).rgb;
   float chain=1.-smoothstep(.0,.015+fwidth(local.y)*1.1,abs(fract(local.y+.5)-.5));
   p*=1.-.048*chain;
 }
 float ao=.78+.10*max(N.y,0.)+.19*max(0.,diff)*shadow;
 vec3 col=p*ao+.02*(hash(gl_FragCoord.xy)-.5);
 float edge=smoothstep(69.,95.,length(local.xz));
 outColor=vec4(mix(col,vec3(.916,.93,.896),edge),1.);
}`;
function make(a,b){
 const ret=gl.createProgram();
 for(let [t,s] of [[gl.VERTEX_SHADER,a],[gl.FRAGMENT_SHADER,b]]){
  const u=gl.createShader(t);gl.shaderSource(u,s);gl.compileShader(u);
  if(!gl.getShaderParameter(u,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(u));
  gl.attachShader(ret,u);gl.deleteShader(u)
 }
 gl.linkProgram(ret);if(!gl.getProgramParameter(ret,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(ret));
 return [ret,Object.fromEntries(['center','hor','up','forward','extent','board','shade','layer'].map(k=>[k,gl.getUniformLocation(ret,k)]))]
}
function init(){
 if(!gl){$('err').hidden=false;return}
 program=make(vert,frag);
 baseProgram=make('#version 300 es\nprecision highp float;layout(location=0) in vec3 P;'+sun+'void main(){gl_Position=vec4(toSun(P),1.);}', '#version 300 es\nprecision highp float;void main(){}');
 geoBuffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,geoBuffer);
 for(let i=0;i<2;i++){gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,3,gl.FLOAT,false,24,i*12)}
 gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.clearColor(.916,.93,.896,1);
 tx=gl.createTexture();depth=gl.createTexture();readFbo=gl.createFramebuffer();
 function bind(tex,min,mag){
  gl.bindTexture(gl.TEXTURE_2D,tex);
  for(let f of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,f,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,min);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,mag)
 }
 gl.activeTexture(gl.TEXTURE0);bind(tx,gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);
 gl.activeTexture(gl.TEXTURE1);bind(depth,gl.NEAREST,gl.NEAREST);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,2048,2048,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
 gl.bindFramebuffer(gl.FRAMEBUFFER,readFbo);
 gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,depth,0);
 gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
 if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Sombra');
 gl.bindFramebuffer(gl.FRAMEBUFFER,null)
}
function board(){
 const l=document.createElement('canvas'),s=2048;l.width=s;l.height=s;
 const b=l.getContext('2d',{alpha:false});
 b.translate(s*.5,s*.5);b.scale(s/192,s/192);b.lineJoin=b.lineCap='round';
 b.fillStyle='#ced6b9';b.fillRect(-96,-96,192,192);
 function path(a,close){
   b.moveTo(...a[0]);a.slice(1).forEach(o=>b.lineTo(...o));if(close)b.closePath()
 }
 function polygon([a,...inner],col){
   b.beginPath();path(a,true);for(let z of inner)path(z,true);b.fillStyle=col;b.fill('evenodd')
 }
 function road(p,w,c){
   b.beginPath();path(p,false);b.strokeStyle=c;b.lineWidth=w;b.stroke()
 }
 for(let [t,...r] of zone.fondo)if(t==='plaza')polygon(r,'#e1ccaa');
 for(let [t,w,r]of zone.rutas){
   let train=t==='tren';
   if(t==='pasos')continue;
   road(r,w+.34,train?'#a6998d':'#b8b59f');
   road(r,w,({calles:'#ddc39f',principales:'#a09f92',carreteras:'#afa999',tren:'#afa89c'})[t]||'#d8ccaf');
   if(train){road(r,1.72,'#716960');road(r,1.4,'#d7c6a9');b.setLineDash([.3,.52]);road(r,2.4,'#837865');b.setLineDash([])}
 }
 for(let [t,w,r]of zone.rutas)if(t==='pasos')road(r,w,'#eedfc5');
 for(let [t,...r] of zone.fondo)if(t==='agua')polygon(r,'#78b6bd');
 let bordo=zone.borde.slice();bordo.push(bordo[0]);b.setLineDash([.6,.5]);road(bordo,.19,'#9b5327');b.setLineDash([]);
 if(!zone.paso)for(let g of zone.puerta){
  road(g.eje,g.luz,'#218075');b.setLineDash([.45,.28]);road(g.eje,.15,'#fcfff3');b.setLineDash([])
 }
 if(zone.paso){road(zone.paso,zone.giro?3.2:1.3,'#298c79');b.setLineDash([.5,.4]);road(zone.paso,.13,'#fff6de');b.setLineDash([])}
 let [w,d]=zone.medidas;b.fillStyle='rgba(202,102,46,.7)';
 if(zone.id==='AL01'){b.fillRect(-w/2,-d/2,w/2-.65,d);b.fillRect(.65,-d/2,w/2-.65,d)}
 else if(!zone.giro)b.fillRect(-w/2,-d/2,w,d);
 b.strokeStyle='#8c4026';b.lineWidth=.15;b.strokeRect(-w/2,-d/2,w,d);
 gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,tx);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,l);gl.generateMipmap(gl.TEXTURE_2D)
}
function geometry(){
 let arr=[];const first=()=>arr.length/6;
 function tri(a,b,c,col){arr.push(...a,...col,...b,...col,...c,...col)}
 function quad(a,b,c,d,col){tri(a,b,c,col);tri(a,c,d,col)}
 function slab(p,lo,hi,col,top=col){
  let a=p.map(([x,z])=>[x,lo,z]),b=p.map(([x,z])=>[x,hi,z]);
  for(let i=0;i<4;i++){let j=(i+1)%4;quad(a[i],a[j],b[j],b[i],col)}
  quad(...b,top)
 }
 const rectangle=(a,b,c,d)=>[[a,b],[c,b],[c,d],[a,d]];
 const tree=([x,y,z,r,h,tr,pine,bush])=>{
  let salt=Math.abs(Math.sin(x*109+z*193));
  let tone=.76+.24*salt;
  const col=(pine?[.28,.47,.38]:bush?[.53,.655,.38]:[.434,.59,.395]).map(t=>t*tone);
  let u=(a,b)=>Array.from({length:8},(_,i)=>[x+r*b*Math.cos(i*.25*Math.PI+salt),y+h*a,z+r*b*Math.sin(i*.25*Math.PI+salt)]);
  let n=Math.max(.08,Math.min(.31,tr*.62));
  if(!bush)slab(rectangle(x-n,z-n,x+n,z+n),y-.16,y+h*.68,[.39,.31,.234]);
  let rings=pine?[[.18,.27],[.26,.91],[.59,.66],[1.,.04]]:bush?[[0.,.71],[.38,1],[.86,.74],[1.,.18]]:[[.32,.2],[.49,.89],[.72,1],[.93,.67],[1.,.12]];
  let a=u(...rings[0]);for(let p of rings.slice(1)){
   let b=u(...p);for(let i=0;i<8;i++){let j=(i+1)%8;quad(a[i],a[j],b[j],b[i],col)}a=b
  }
  for(let i=1;i<7;i++)tri(a[0],a[i],a[i+1],col)
 };
 let {inicio:[x0,z0],ancho:n,cot:q}=zone.suelo;
 const pt=i=>{
  let x=x0+(i%n)*6,z=z0+Math.floor(i/n)*6;
  let [a,b]=zone.eje;
  return [x*a[0]+z*a[1],q[i],x*b[0]+z*b[1]]
 };
 for(let i=0;i<n-1;i++)for(let j=0;j<n-1;j++){
  let a=i*n+j;quad(pt(a+1),pt(a+n+1),pt(a+n),pt(a),[1,1,1])
 }
 indices=[0,first()];
 for(let [p,l,h,ed] of zone.vecinos)slab(p,l,h,ed?[.92,.887,.80]:[.75,.727,.637],ed?[.70,.656,.577]:[.78,.753,.689]);
 indices.push(first());
 for(let a of zone.plantas)tree(a);
 indices.push(first());
 let [w,b,h]=zone.medidas;let gap=zone.giro?3.2:zone.id==='AL01'?1.3:0;
 const modelColor=[.835,.357,.182],roof=[.948,.564,.292];
 if(!gap)slab(rectangle(-w/2,-b/2,w/2,b/2),-.72,h,modelColor,roof);
 else if(zone.giro){
  slab(rectangle(-w/2,-b/2,w/2,b/2),-.3,.06,modelColor,roof);
  slab(rectangle(-w/2,-.12,w/2,.12),.061,.069,[.21,.60,.53]);
  slab(rectangle(-.57,gap/2,.57,b/2),-.1,h,modelColor,roof)
 }else{
  slab(rectangle(-w/2,-b/2,-gap/2,b/2),-.4,h,modelColor,roof);
  slab(rectangle(gap/2,-b/2,w/2,b/2),-.4,h,modelColor,roof)
 }
 for(let gate of zone.puerta){
  let [x,y,z]=gate.pt,l=gate.luz/2,dx=zone.giro?.04:l,dz=zone.giro?l:.04;
  slab(rectangle(x-dx,z-dz,x+dx,z+dz),y-.18,gap?.082:2.47,[.049,.366,.32],[.12,.52,.45])
 }
 indices.push(first());
 gl.bindBuffer(gl.ARRAY_BUFFER,geoBuffer);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(arr),gl.STATIC_DRAW)
}
function draws(u){
 for(let i=0;i<4;i++){
  if((i===2&&!trees)||(i===3&&!model))continue;
  if(u)gl.uniform1i(u.layer,i);
  gl.drawArrays(gl.TRIANGLES,indices[i],indices[i+1]-indices[i])
 }
}
function shadows(){
 if(!gl)return;
 gl.bindFramebuffer(gl.FRAMEBUFFER,readFbo);gl.viewport(0,0,2048,2048);gl.clear(gl.DEPTH_BUFFER_BIT);gl.useProgram(baseProgram[0]);
 gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.05,2);draws();
 gl.disable(gl.POLYGON_OFFSET_FILL);gl.bindFramebuffer(gl.FRAMEBUFFER,null)
}
function update(){
 if(!zone)return;
 const [w,h]=[cv.clientWidth||410,cv.clientHeight||410],sw=half*Math.max(1,w/h),sh=half*Math.max(1,h/w);
 let meter=sw*2/w,n=[.5,1,2,5,10,20,50].filter(u=>u/meter<110).pop()||.5;
 $('scale').textContent=toM(n)+' m';$('ruler').style.width=Math.round(n/meter)+'px';
 $('needle').style.transform='rotate('+(-zone.angulo-yaw*180/Math.PI)+'deg)';
 for(let k of ['tres','top','face','back','g0','g1','trees','limit'])$(k).setAttribute('aria-pressed',String(k==='trees'?trees:k==='limit'?model:k===mode));
 $('version').textContent=model?'Volumen propuesto':'Solar libre';
 if(!gl||!program)return;
 let mult=Math.min(2,window.devicePixelRatio||1);
 if(cv.width!==Math.round(w*mult)||cv.height!==Math.round(h*mult)){cv.width=Math.round(w*mult);cv.height=Math.round(h*mult)}
 gl.viewport(0,0,cv.width,cv.height);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 const C=Math.cos(yaw),S=Math.sin(yaw),U=Math.cos(pitch),V=Math.sin(pitch);
 gl.useProgram(program[0]);let u=program[1];
 gl.uniform3fv(u.center,pan);gl.uniform3fv(u.hor,[C,0,-S]);gl.uniform3fv(u.forward,[S*U,-V,C*U]);gl.uniform3fv(u.up,[V*S,U,V*C]);
 gl.uniform2f(u.extent,sw,sh);
 gl.uniform1i(u.board,0);gl.uniform1i(u.shade,1);draws(u)
}
function camera(k){
 mode=k;let [w,d,h]=zone.medidas;
 let side=zone.giro?Math.PI/2:0;
 let [ang,el,scale]=({tres:[-.61+side,.85,zone.medidas[0]>11?39:23],top:[0,Math.PI*.5-1e-5,32],face:[side,.54,Math.max(14,w*.92)],back:[side+Math.PI,.54,Math.max(14,w*.92)],g0:[side+.33,.78,11],g1:[side+Math.PI-.33,.78,11]})[k];
 const puntos={"TO01":{"g1":[-0.44,1.06],"face":[0,0.9],"back":[-0.44,1.17]},"KR01":{"g1":[0.68,1.2],"back":[0.22,1.17],"g0":[-0.33,0.77],"face":[-0.22,0.72]},"SI01":{"face":[0.44,1.05],"g0":[0.44,0.91],"tres":[0.44,0.86],"back":[0,0.72]},"PU01":{"g1":[-0.44,0.77],"back":[-0.68,0.57]},"NI01":{"tres":[0.87,1.01],"face":[0.68,0.57],"g1":[0.33,1.265],"back":[0,1.295]},"VO01":{"face":[-0.44,0.57],"back":[-0.22,0.72]},"SO01":{"face":[0.21,0.57],"back":[-0.44,0.9]},"GR01":{"tres":[-0.21,1.22],"g1":[-1.15,1.405],"face":[0,1.16],"back":[-0.62,1.29],"g0":[0,1.16]},"AL01":{"tres":[-0.44,1.14],"g1":[0,1.32],"face":[0.68,1.02],"back":[0,1.32],"g0":[0,1.1]},"GA01":{"back":[-0.68,1.05],"g1":[-0.44,1.06]},"NO01":{"face":[-0.22,0.72],"g0":[0,0.91]},"LU01":{"g0":[0,0.91],"tres":[0.22,1.01],"face":[0,0.72],"back":[-0.68,0.72]},"PE01":{"face":[0,0.9],"back":[-0.68,0.57]},"SL01":{"g1":[0.44,0.91],"back":[0.44,1.05]}};
 let giro=puntos[zone.id]?.[mode];
 if(giro){ang+=giro[0];el=giro[1]}
 yaw=ang;pitch=el;half=scale;pan=[0,k==='top'?0:h*.2,0];
 if(k[0]==='g'){
  let g=zone.puerta[Number(k[1])];pan=[g.pt[0],.7,g.pt[2]];half=Math.max(9,w*.57)
 }
 update()
}
function place(id){
 act=Math.max(0,names.indexOf(id));zone=data.zonas[names[act]];
 $('choose').value=zone.id;$('title').textContent=zone.titulo;
 $('sub').textContent=zone.id+'  ·  Entorno '+(act+1)+' de '+names.length;
 $('city').textContent=zone.nombre;
 $('space').textContent=zone.medidas.map(v=>toM(v)).join(' × ')+' m';
 $('expl').textContent=zone.giro?'La báscula ocupa el desvío de carga. El carril de 3,20 m queda libre. La altura indicada corresponde al indicador.':zone.id==='AL01'?'Dos grupos de colmenas dejan un corredor de 1,30 m. Se conserva el suelo entre ambos.':'La base indica el espacio para el edificio. El prisma alcanza la altura propuesta. Desactiva Volumen para ver el solar vacío.';
 $('mark').textContent='X '+toM(zone.puesto[0])+'   ·   Z '+toM(zone.puesto[2])+'   ·   Giro '+toM(zone.angulo)+'°';
 $('levels').innerHTML='Cota de referencia <b>'+toM(zone.puesto[1])+' m</b><br><span class="hint">Ancho, fondo y altura en metros. Las marcas verdes de los frentes sitúan los pasos.</span>';
 $('sig').textContent='WRP '+data.mundo.slice(0,8);
 $('map').href='Mapa.html#'+zone.id;$('profile').href='Encaje.html#'+zone.id;$('card').href='Taller.html#'+zone.id;
 $('gate').replaceChildren();zone.puerta.forEach((g,i)=>{
  let b=document.createElement('button');b.textContent=g.nombre[0].toUpperCase()+g.nombre.slice(1);b.id='g'+i;
  let m=document.createElement('b');m.textContent=toM(g.luz)+' m';b.append(m);$('gate').append(b);b.onclick=()=>camera(b.id)
 });
 if(gl){board();geometry();shadows()}
 camera('tres')
}
function go(k){location.hash=names[(act+k+names.length)%names.length]}
function rotate(x,y){mode='free';yaw+=x;pitch=Math.max(.29,Math.min(Math.PI*.5-1e-5,pitch+y));update()}
function zoom(v){half=Math.max(6,Math.min(76,half*Math.exp(v)));update()}
let drag=null;
cv.onpointerdown=e=>{drag=[e.pointerId,e.clientX,e.clientY];cv.setPointerCapture(e.pointerId)};
cv.onlostpointercapture=()=>drag=null;
cv.onpointermove=e=>{if(!drag||drag[0]!==e.pointerId)return;rotate((drag[1]-e.clientX)*.006,(drag[2]-e.clientY)*.005);drag=[e.pointerId,e.clientX,e.clientY]};
cv.onkeydown=e=>{
 let a={ArrowUp:[0,.067],ArrowDown:[0,-.067],ArrowLeft:[-.08,0],ArrowRight:[.08,0]}[e.key];if(a){e.preventDefault();rotate(...a)}
 if(e.key==='+'||e.key==='=')zoom(-.13);if(e.key==='-')zoom(.13)
};
cv.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.sign(e.deltaY)*.105)},{passive:false});
$('bg').onclick=()=>zoom(-.23);$('sm').onclick=()=>zoom(.23);
for(let id of ['tres','top','face','back'])$(id).onclick=()=>camera(id);
$('reset').onclick=()=>{model=trees=true;shadows();camera('tres')};$('trees').onclick=()=>{trees=!trees;shadows();update()};
$('limit').onclick=()=>{model=!model;shadows();update()};
for(let k of names)$('choose').append(new Option(k+'  ·  '+data.zonas[k].nombre,k));
$('choose').onchange=e=>location.hash=e.target.value;$('prev').onclick=()=>go(-1);$('next').onclick=()=>go(1);
try{
 init();place(location.hash.slice(1));
 addEventListener('hashchange',()=>place(location.hash.slice(1)));addEventListener('resize',update)
}catch(e){$('err').hidden=false;throw e}
</script></body></html>'''
