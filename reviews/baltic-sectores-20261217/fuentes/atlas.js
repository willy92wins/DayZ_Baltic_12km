'use strict';
const $=id=>document.getElementById(id);
const db=JSON.parse($('data').textContent),M=12288,cv=$('map'),ctx=cv.getContext('2d',{alpha:false}),bg=new Image();
const vars=['A','B','C'],pins=db.lugares,shots=db.fotos,ss=db.sectores,net=db.lineas,roll=shots.flatMap(q=>q.tomas.map(d=>({...d,id:q.id,titulo:q.titulo})));
const rect=(a,b)=>a[0]<b[2]&&a[2]>b[0]&&a[1]<b[3]&&a[3]>b[1];
const E=x=>String(x??'').replace(/[<>&"']/g,s=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[s]));
const get=(id,a=pins)=>a.find(p=>p.id===id),poi=o=>o.id.startsWith('P'),big=o=>['Ciudad','Cabecera'].includes(o.tipo);
const num=(x,z=0)=>Number(x).toLocaleString('es-ES',{maximumFractionDigits:z}),dist=d=>d>=1000?num(d/1000,2)+' km':num(d,1)+' m';
const pos=p=>'X '+num(p[0],1)+' · Z '+num(p[1],1),pad=v=>String(v).padStart(2,'0'),clamp=(n,x,y)=>Math.min(y,Math.max(x,n));
const clean=s=>s.toLowerCase().normalize('NFD').replace(/\p{Diacritic}/gu,'');
const isMobile=()=>window.matchMedia('(max-width:760px)').matches;
const selection=new Map(),indexOf=o=>selection.get(o.id)??0,op=(o,k=indexOf(o))=>k===0?o:o.variantes[k-1],centre=t=>[((t-1)%4+.5)*3072,M-(Math.floor((t-1)/4)+.5)*3072];
let focus=[M*.5,M*.5],zoom=1,scale=0,mode='plan',active=null,alt=0,metric='vegetacion',spot=null,pick=null;
let width=0,height=0,base=0,dpr=1,pending=0,filter='',kind='',section=0,marks=[],stamps=[],scrollList=0,photoNo=0;
const setting={principales:true,carreteras:true,pistas:false,caminos:true,tren:true,estaciones:true,lugares:true,hitos:true,tomas:false,copas:true,reticula:false,nombres:true};
const layers={principales:'Carreteras principales',carreteras:'Red secundaria',pistas:'Huellas rurales previas',caminos:'Sendas y enlaces',tren:'Ferrocarril',estaciones:'Estaciones',lugares:'Localidades propuestas',hitos:'Puntos de interés',tomas:'Vistas de jugador',copas:'Vegetación de cerca',reticula:'Cuadrícula de sectores',nombres:'Nombres'};
const colors=['#365b65','#69b6b1','#f3d577','#ed8844','#b42439'];
const mapPoint=p=>[width*.5+(p[0]-focus[0])*scale,height*.5-(p[1]-focus[1])*scale],world=(x,y)=>[focus[0]+(x-width*.5)/scale,focus[1]-(y-height*.5)/scale];
function setBounds(){scale=base*zoom;focus=focus.map(a=>clamp(a,0,M))}
function change(p,z){focus=[...p];zoom=clamp(z,1,80);setBounds();draw()}
function draw(){if(!pending)pending=requestAnimationFrame(render)}
function resize(){const r=cv.getBoundingClientRect();width=r.width;height=r.height;dpr=Math.min(devicePixelRatio||1,2.2);cv.width=Math.round(width*dpr);cv.height=Math.round(height*dpr);base=Math.max(1,Math.min(width-20,height-26))/M;setBounds();draw()}
function home(){change([M/2,M/2],1)}
function fit(places,minimum=430){let a=places.map(p=>p[0]),b=places.map(p=>p[1]),d=Math.min(...a),e=Math.max(...a),f=Math.min(...b),g=Math.max(...b);
 change([(d+e)/2,(f+g)/2],Math.min((width-83)/Math.max(minimum,e-d),(height-86)/Math.max(minimum,g-f))/base)}
function zoomOn(z,x=width/2,y=height/2){
 const q=world(x,y);zoom=clamp(z,1,80);scale=base*zoom;
 if(zoom===1){home();return}
 change([q[0]-(x-width/2)/scale,q[1]+(y-height/2)/scale],zoom)}
function clip(p,margin=8){return p[0]>=-margin&&p[1]>=-margin&&p[0]<=width+margin&&p[1]<=height+margin}
function path(p){const a=new Path2D();for(const q of p)a.lineTo(q[0],-q[1]);return a}
const lines=Object.fromEntries(['caminos','pistas','principales','carreteras','tren'].map(k=>[k,net[k].map(p=>{const x=p.map(q=>q[0]),z=p.map(q=>q[1]);return {a:path(p),bb:[Math.min(...x),Math.min(...z),Math.max(...x),Math.max(...z)]}})]));
function stroke(a,col,size,dash=[]){ctx.lineWidth=size/scale;ctx.strokeStyle=col;ctx.setLineDash(dash.map(d=>d/scale));ctx.stroke(a)}
function route(p,col,size=2,dash=[]){ctx.save();ctx.translate(...mapPoint([0,0]));ctx.scale(scale,scale);stroke(path(p),col,size,dash);ctx.restore()}
function network(){
 const [x0,z1]=world(-8,-8),[x1,z0]=world(width+8,height+8),bb=[x0,z0,x1,z1];
 const conf=[['pistas','#e1b06f',.73,[2,3],2.7],['caminos','#cfefa4',1,[4,2],1.45],['carreteras','#f3dfb2',1,[],1],['principales','#f3b35b',1.45,[],1],['tren','#eff3ee',1.18,[3,3],1]];
 ctx.save();ctx.translate(...mapPoint([0,0]));ctx.scale(scale,scale);ctx.lineJoin='round';ctx.lineCap='round';
 for(const [k,col,w,dash,at]of conf)if(setting[k]&&zoom>=at){
  const pp=lines[k].filter(q=>rect(q.bb,bb)),r=w*clamp(Math.pow(zoom,.34),1,3.8);
  ctx.globalAlpha=mode==='carga'?.50:1;
  for(const z of pp)stroke(z.a,k==='tren'?'#3a3434':'#19382caf',r+(k==='tren'?1.66:1.04));
  for(const z of pp)stroke(z.a,col,r,dash);
 }
 ctx.restore()
}
const thermal={};
function intensity(arr,k){
 const c=document.createElement('canvas');c.width=c.height=96;let g=c.getContext('2d'),v=Math.max(...arr);
 for(let i=0;i<arr.length;i++){
  if(!arr[i])continue;
  const r=Math.pow(arr[i]/v,k==='caras_cerca'?.75:1)*4,t=clamp(Math.floor(r),0,3),a=colors[t],b=colors[t+1];
  g.fillStyle='rgb('+[1,3,5].map(x=>Math.round(parseInt(a.slice(x,x+2),16)*(1-r+t)+parseInt(b.slice(x,x+2),16)*(r-t))).join(',')+')';
  g.fillRect(i%96,Math.floor(i/96),1,1);
 }
 return c
}
function grid(){
 const s=3072*scale;
 ss.forEach((v,i)=>{
  const t=i+1,c=centre(t),[x,y]=mapPoint([c[0]-1536,c[1]+1536]),chosen=active===t&&mode==='sector';
  if(chosen){ctx.fillStyle='#efeeb71a';ctx.fillRect(x,y,s,s)}
  ctx.strokeStyle=chosen?'#f9d996':'#fffde27d';ctx.lineWidth=chosen?3:1;ctx.strokeRect(x,y,s,s);
  if(s<53)return;
  ctx.fillStyle=chosen?'#fcdb8f':'#14342eeb';ctx.fillRect(x+4,y+4,26,21);ctx.fillStyle=chosen?'#1f372f':'#fff7dd';ctx.font='bold 12px Segoe UI,sans-serif';ctx.fillText(pad(t),x+10,y+19);
  if(mode==='sector'&&s>145&&setting.nombres)label(mapPoint(c),v.sector,0,true)
 })
}
function point(p,kind,color,size,on=false,mark=''){
 const [x,y]=p;
 ctx.save();ctx.translate(x,y);
 if(on){ctx.beginPath();ctx.arc(0,0,size+4,0,Math.PI*2);ctx.strokeStyle='#ffefb9';ctx.lineWidth=2;ctx.stroke()}
 ctx.fillStyle=color;ctx.strokeStyle='#142d24';ctx.lineWidth=1.35;ctx.beginPath();
 if(kind==='h'){ctx.moveTo(0,-size*1.27);ctx.lineTo(size*1.27,0);ctx.lineTo(0,size*1.27);ctx.lineTo(-size*1.27,0);ctx.closePath()}
 else if(kind==='t')ctx.rect(-size,-size,size*2,size*2);
 else ctx.arc(0,0,size,0,Math.PI*2);
 ctx.fill();ctx.stroke();
 if(mark){ctx.fillStyle='#173828';ctx.font='700 11px Segoe UI,sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(mark,0,0)}
 ctx.restore()
}
function label(p,txt,r,mid=false){
 if(!clip(p,5))return;
 ctx.font=(mid?'600 13':'600 12')+'px Segoe UI,sans-serif';
 let w=ctx.measureText(txt).width+11;
 for(const [x,y]of mid?[[p[0]-w/2,p[1]-10]]:[[p[0]+r+5,p[1]-10],[p[0]-w-r-5,p[1]-10],[p[0]-w/2,p[1]-23-r],[p[0]-w/2,p[1]+r+4]]){
  const box=[x-2,y-2,x+w+2,y+22];if(x<1||y<0||x+w>=width||y+20>height-32||stamps.some(b=>rect(b,box)))continue;
  ctx.fillStyle=mid?'#102f2de8':'#122e28d6';ctx.fillRect(x,y,w,20);ctx.fillStyle='#fff9e7';ctx.fillText(txt,x+5,y+14);stamps.push(box);return true
 }
}
function sectorOf(p){return clamp(1+Math.floor(p[0]/3072),1,4)+4*clamp(Math.floor((M-p[1])/3072),0,3)}
function listing(){
 return pins.filter(q=>{
 const o=op(q);if(section&&o.sector!==section)return false;
 if(kind==='bajadas'&&!db.bajadas?.[q.id])return false;
 if(kind==='hitos'&&!poi(q)||kind==='lugares'&&poi(q)||kind&&!['lugares','hitos','bajadas'].includes(kind)&&kind!==q.tipo)return false;
 return !filter||clean(q.nombre+' '+q.tipo+' '+q.id+' '+(q.etiqueta||'')+' '+(q.nota||'')).includes(clean(filter))})
}
function makeMarks(){
 const captions=[];
 function add(q,key,labelText,type,color,r,on,show,short='',letter=''){
  const p=mapPoint(q);if(!clip(p,13))return;
  marks.push({p,key,label:labelText,r});point(p,type,color,r,on,letter);
  if(show&&setting.nombres)captions.push([p,short||labelText,r])
 }
 const chosen=mode==='plan'&&active!==null?get(active):null;
 if(mode==='plan'&&chosen){
  const dest=op(chosen,alt);
  const a=db.entradas[active],costa=(!alt&&db.bajadas?.[active]);
  if(costa){
   const pie=costa.plano.concat([costa.agua]),fondo=[costa.agua,costa.fin];
   route(pie,'#122832',4.7);route(pie,'#f9e6ac',2.4,[6,3]);
   route(fondo,'#143542',4.5);route(fondo,'#7be0ff',2.5);
   point(mapPoint(costa.agua),'o','#7be0ff',5.3);point(mapPoint(costa.fin),'t','#7be0ff',3.3);
  }
  if(setting.copas&&scale>1.38){
   const [cx,cy]=mapPoint(dest.p);
   ctx.save();ctx.beginPath();ctx.arc(cx,cy,30*scale,0,Math.PI*2);ctx.strokeStyle='#ffedb9ec';ctx.setLineDash([6,6]);ctx.lineWidth=1.3;ctx.stroke();ctx.restore()
  }
  if(a&&!alt){route(a.p,'#082b25',4);route(a.p,'#51e5d4',2.4,[10,4])}
  if(dest.tramo?.length){route(dest.tramo,'#1d3524',5);route(dest.tramo,'#ffb235',2.8)}
  if(chosen.osm){route([chosen.ref,dest.p],'#fff4cdba',1.55,[3,4]);point(mapPoint(chosen.ref),'t','#f9f4d0',3)}
  if(a&&!alt)point(mapPoint(a.inicio),'t','#51e5d4',5);
  if(dest.tramo?.length)point(mapPoint(dest.enlace),'t','#ffbd5b',4)
 }
 if(setting.estaciones&&mode!=='carga')net.estaciones.forEach((e,i)=>add(e.p,'t'+i,'Estación de '+e.nombre,'t','#b2e3ed',zoom>2?4:3,false,zoom>5,e.nombre));
 if(mode!=='carga'){
  const list=mode==='plan'?listing():pins;
  for(const q of list.slice().reverse()){
   if(q===chosen||!setting[poi(q)?'hitos':'lugares'])continue;
   if(mode==='sector'&&!big(q)&&zoom<2)continue;
   const hit=poi(q),color=hit?'#f1bd62':big(q)?'#f48b52':'#fff6d8',r=hit?4.7:q.tipo==='Ciudad'?7.5:big(q)?5.6:4.2;
   add(op(q).p,q.id,q.nombre,hit?'h':'o',color,r,false,mode!=='sector'&&!chosen&&(zoom>4.5||(!hit&&zoom>2.65)||big(q)||list.length<10))
  }
 }
 if(chosen){
  [0,1,2].filter(v=>v!==alt).concat([alt]).forEach(i=>add(op(chosen,i).p,'@'+i,vars[i]+' · '+chosen.nombre,'o',i===alt?'#fca850':'#fff1c8',10,i===alt,false,'',vars[i]))
 }
 if((setting.tomas||mode==='vista')&&mode!=='carga'){
  const group=[],size=9.6;
  const lista=shots.filter(q=>mode!=='vista'||!section||section===q.sector||q.id===active).sort((a,b)=>Number(b.id===active)-Number(a.id===active));
  for(const q of lista){
   const [x,y]=mapPoint(q.p),[a,b]=mapPoint(q.mira),u=Math.atan2(b-y,a-x);
   if(x<0||y<0||x>width||y>height)continue;
   const on=mode==='vista'&&q.id===active;
   let p=[x,y],score=Infinity;
   for(let v=0;v<=82;v+=4){
    for(let i=0;i<(v?32:1);i++){
     const l=u+Math.PI+i*Math.PI/16,m=x+v*Math.cos(l),n=y+v*Math.sin(l);
     if(m<13||n<13||m>width-13||n>height-28||stamps.some(box=>rect(box,[m-12,n-12,m+12,n+12])))continue;
     if(group.some(z=>Math.hypot(m-z.p[0],n-z.p[1])<(on||z.on?27:23)))continue;
     let cost=v+.25*(1-Math.cos(l-u-Math.PI));
     for(const a of marks)if(Math.hypot(m-a.p[0],n-a.p[1])<a.r+size+2)cost+=on?0:22;
     if(cost<score){p=[m,n];score=cost}
    }
    if(v>=score)break
   }
   if(zoom>2.65||on){
    ctx.beginPath();ctx.moveTo(x,y);ctx.arc(x,y,31,u-.50,u+.50);ctx.closePath();ctx.fillStyle=on?'#fdecb775':'#9ae0ff5c';ctx.fill()
   }
   if(Math.hypot(p[0]-x,p[1]-y)>3){
    ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(...p);ctx.lineWidth=3.2;ctx.strokeStyle='#132e32dc';ctx.stroke();ctx.lineWidth=1.35;ctx.strokeStyle='#aee0fb';ctx.stroke();
    point([x,y],'o','#bfeaff',2.4)
   }
   group.push({q,p,on})
  }
  for(const {q,p,on}of group){
   marks.push({p,key:q.id,label:q.id+' · '+q.titulo,r:size});
   point(p,'o',on?'#fce5a2':'#aee0fb',size,on,q.id.slice(-2));
   if(setting.nombres&&zoom>2.8)captions.push([p,q.titulo,size])
  }
 }
 for(const {p:[x,y],r}of marks)stamps.push([x-r,y-r,x+r,y+r]);
 captions.reverse().forEach(x=>label(...x))
}
let chips=null,tiles=null;
function arboleda(){
 if(!setting.copas||mode==='carga'||scale<.64)return;
 if(!chips){
  const u8=s=>{let b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return a};
  tiles=new Uint32Array(u8(db.copas.rejilla).buffer);chips=u8(db.copas.plantas);
  if(tiles.length!==36865||tiles[tiles.length-1]*3!==chips.length)throw Error('Cuadrícula de vegetación');
 }
 const box=(q)=>world(...q).map(x=>clamp(Math.floor(x/64),0,191));
 let [i0,j1]=box([-10,-10]),[i1,j0]=box([width+10,height+10]);
 const groups=[[],[],[],[],[]],classcolor=['#173e32','#57804b','#72712b','#c4b26e','#664b34'];
 for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){
  const t=i+192*j,l=tiles[t+1]*3;
  for(let m=tiles[t]*3;m<l;m+=3){
   const code=chips[m+2],id=code>>5;
   if(id>1&&scale<1.38)continue;
   const x=(i*64+.125+chips[m]*.25-focus[0])*scale+width*.5,y=(focus[1]-j*64-.125-chips[m+1]*.25)*scale+height*.5;
   const r=(code&31)*.25;
   groups[id].push([x,y,id<2?clamp(r*.63*scale,1.15,3.8*scale):clamp(r*.45*scale,.9,1.25*scale)])
  }
 }
 ctx.save();
 for(let id of [3,2,4,0,1]){
  const a=groups[id];if(!a.length)continue;
  const opacity=clamp((scale-.59)*1.6,0,1);
  ctx.beginPath();ctx.fillStyle=classcolor[id];
  for(let [x,y,r]of a){
   if(id===4){ctx.rect(x-r*.85,y-.33*r,1.7*r,.66*r)}
   else {ctx.moveTo(x+r,y);ctx.arc(x,y,r,0,2*Math.PI)}
  }
  ctx.globalAlpha=opacity*(id<2?.54:.68);ctx.fill();
  if(scale>1.3){
   ctx.strokeStyle=id<2?'#f0f3cb':'#1f331b';ctx.globalAlpha=opacity*(id<2?.48:.29);ctx.lineWidth=.67;ctx.stroke()
  }
  if(id<2&&scale>1.08){
   ctx.beginPath();ctx.fillStyle=id?'#d4e5ac':'#8faf84';
   for(let [x,y,r]of a){let f=clamp(r*.16,.73,1.9);ctx.moveTo(x+f,y);ctx.arc(x,y,f,0,2*Math.PI)}
   ctx.globalAlpha=opacity*.92;ctx.fill()
  }
 }
 ctx.restore()
}
function bajada(k,o){
 const f=db.bajadas?.[k];if(!f||o)return '';
 const m=Math.ceil(Math.max(1,...f.calado)*2)/2,pt=f.calado.map((x,i)=>[18+13.2*i,18+61*Math.max(0,x)/m]),line=pt.map(p=>p.map(x=>x.toFixed(2)).join(',')).join(' ');
 const aviso=k==='P06'?' Frente somero, apropiado para un varadero en seco.':k==='P26'||k==='P09'?' Hay agua más cerca que pertenece a otro cauce.':'';
 const fondo='<svg id="costaGrafico" viewBox="0 0 302 110" width="100%" role="img" aria-label="Perfil de profundidad desde la orilla hasta veinte metros. Escala vertical hasta '+num(m,1)+' metros">'+
 '<rect width="302" height="110" rx="10" fill="#ece7d9"/><polygon points="18,18 282,18 '+line.split(" ").reverse().join(' ')+'" fill="#a3d8e1"/>'+
 '<g stroke="#313d35" stroke-width=".6" opacity=".35" stroke-dasharray="2 3">'+[18,48.5,79].map(y=>'<path d="M18,'+y+' H282"/>').join('')+'</g>'+
 '<polyline points="'+line+'" fill="none" stroke="#674a2d" stroke-width="2.3" stroke-linejoin="round"/><path d="M18,18 H282" stroke="#1b6474" stroke-width="1.6"/>'+
 '<g font-size="10.5" fill="#243f41" font-weight="600"><text x="18" y="12">Agua</text><text x="282" y="12" text-anchor="end">Fondo hasta '+num(m,1)+' m</text>'+
 [0,5,10,15,20].map(j=>'<text x="'+(18+13.2*j)+'" y="99" text-anchor="middle">'+j+' m</text>').join('')+'</g></svg>';
 return '<h2>A pie hasta el agua</h2><p class="muted">'+E(f.masa)+' · El trazo crema lleva a la orilla. La línea azul mide el fondo desde allí.'+aviso+'</p>'+
 press('data-action="shore"','Ver recorrido y orilla','primary quiet wide')+
 table([['Distancia a pie',dist(f.distancia)],['Orilla',pos(f.agua)],['Máxima antes del tramo final',num(f.pendiente,1)+' %'],['Último tramo',num(f.largo_costa,1)+' m al '+num(f.inclinacion,1)+' %']])+
 '<h2>Fondo junto a la orilla</h2>'+fondo+
 table([['Profundidad a 5 m',num(f.calado[5],2)+' m'],['Profundidad a 10 m',num(f.calado[10],2)+' m'],['Mínima entre 12 y 20 m',num(f.a12,2)+' m']])+
 '<p class="muted">Perfil central a nivel de referencia. El mínimo cubre 2,8 m de ancho. Es una propuesta para diseñar el acceso. Está pendiente probar el desembarco en lancha.</p>';
}
function huellaLocal(id,opcion){
 if(!db.costes)return '';
 const local=vars.map(v=>db.costes[id+v]),[n,baja,alta,fis,lim]=local[opcion],tope=Math.max(1,...local.map(a=>a[1]));
 let barras=local.map(([plantas,caras],j)=>'<button data-variant="'+j+'" class="row sumario" style="gap:8px;align-items:center;padding:9px 5px" aria-pressed="'+(j===opcion)+'"><b>'+vars[j]+'</b><span style="display:block;flex:1;background:#e6e9de;height:8px;border-radius:4px;overflow:hidden"><span style="display:block;height:100%;width:'+100*caras/tope+'%;background:'+(j===opcion?'#12685b':'#9ab5a5')+'"></span></span><span style="font-size:12px;font-variant-numeric:tabular-nums">'+num(caras)+'</span></button>').join('');
 return '<h2>Vegetación en 128 m a la redonda</h2><p class="muted">Caras del modelo de mayor detalle. Pulsa una barra para comparar el entorno de cada opción.</p><div id="alternativas">'+barras+'</div>'+
 table([['Ejemplares',num(n)],['Caras a menor detalle',num(alta)],['Caras de colisión',num(fis)]])+
 '<p class="muted">Son recuentos en el mapa. El motor escoge el detalle de cada objeto en función de la vista. '+(lim?'Parte del círculo queda fuera del mapa.':'')+'</p>';
}
function censoLocal(id,opcion){
 const v=db.copas.censo[id+vars[opcion]];
 const kinds=['Coníferas','Frondosas','Matorrales','Carrizos','Troncos caídos'];
 return '<h2>A 30 m del emplazamiento</h2>'+table(kinds.map((x,i)=>[x,num(v[i])]))+
 '<p class="muted">Al acercar el mapa se ve el pie de cada ejemplar. Los círculos verde oscuro son coníferas y los claros son frondosas. El tamaño es orientativo. La circunferencia de trazos marca 30 m.</p>'+
 press('data-action="woods"','Acercar al entorno','primary quiet wide')
}
function render(){
 pending=0;marks=[];stamps=[[0,0,64,146],[width-109,0,width,62]];
 ctx.setTransform(dpr,0,0,dpr,0,0);ctx.fillStyle='#12383a';ctx.fillRect(0,0,width,height);
 const [x,y]=mapPoint([0,M]),s=scale*M;
 if(bg.naturalWidth)ctx.drawImage(bg,x,y,s,s);
 if(mode==='carga'){
  if(!thermal[metric])thermal[metric]=intensity(db.matrices[metric],metric);
  ctx.save();ctx.globalAlpha=.78;ctx.imageSmoothingEnabled=false;ctx.drawImage(thermal[metric],x,y,s,s);ctx.restore()
 }
 ctx.save();ctx.beginPath();ctx.rect(x,y,s,s);ctx.clip();arboleda();network();
 if(setting.reticula||mode==='sector')grid();
 if(mode==='carga'&&spot!==null){
  const [u,v]=mapPoint([(spot%96)*128,M-Math.floor(spot/96)*128]);ctx.lineWidth=2;ctx.strokeStyle='white';ctx.strokeRect(u,v,128*scale,128*scale)
 }
 ctx.restore();makeMarks();
 const m=[1,2,5,10,20,25,50,100,200,250,500,1000,2000,3000,5000].filter(q=>q*scale<Math.min(110,width*.26)).pop()||1;
 $('scale').style.width=Math.max(29,m*scale)+'px';$('scale').textContent=dist(m);$('mag').textContent='×'+num(zoom,1)
}
const htmlB=$('body'),fmt=(x,z=0)=>x==null?'—':num(x,z),el=(a,b)=>'<span>'+a+'</span><span>'+b+'</span>',table=v=>'<div class="data">'+v.map(q=>el(...q)).join('')+'</div>';
const dataBox=a=>'<div class="stat">'+a.map(([v,u])=>'<div><b>'+v+'</b><small>'+u+'</small></div>').join('')+'</div>';
const press=(attr,a,cls='primary')=>'<button class="'+cls+'" '+attr+'>'+a+'</button>';
const heading=(k,t,txt='')=>'<div class="intro"><div class="small kicker">'+k+'</div><h1>'+E(t)+'</h1>'+txt+'</div>';
const goBack=(title='Todos los destinos')=>press('data-action="back"','← '+title,'back');
const key=(k,t)=>'<span class="key"><i class="symbol '+k+'"></i>'+t+'</span>';
const sectName=i=>'S'+pad(i)+' · '+E(ss[i-1].sector);
const legRow=(key,v,l,g='')=>'<button class="row" data-key="'+key+'">'+g+'<span class="grow"><b>'+E(v)+'</b><small>'+E(l)+'</small></span><span aria-hidden="true">›</span></button>';
function placeRow(q){let z=op(q),n=indexOf(q);return legRow(q.id,q.nombre,q.tipo+' · S'+pad(z.sector)+(n?' · opción '+vars[n]:''),'<i class="symbol '+(poi(q)?'point':big(q)?'city':'pueblo')+'"></i>')}
function options(list,sel){return list.map(([v,k])=>'<option value="'+E(v)+'"'+(String(v)===String(sel)?' selected':'')+'>'+E(k)+'</option>').join('')}
function filterHTML(vista=false){
 return '<div class="filters">'+(vista?'':'<input id="find" type="search" aria-label="Buscar lugares" placeholder="Buscar por nombre, tipo o uso" value="'+E(filter)+'">')+
 '<div class="selects">'+(vista?'':'<select aria-label="Tipo de lugar" id="kind">'+options([['','Todos'],['lugares','Localidades'],['hitos','Puntos de interés'],...(db.bajadas?[["bajadas","Llegadas al agua"]]:[]),...Array.from(new Set(pins.map(q=>q.tipo))).map(k=>[k,k])],kind)+'</select>')+
 '<select id="where" aria-label="Sector">'+options([[0,vista?'Los 16 sectores':'Sectores'],...ss.map(v=>[v.k,pad(v.k)+' · '+v.sector])],section)+'</select></div><div id="total"></div></div><div id="rows"></div>'
}
function listNow(){
 const q=mode==='vista'?shots.filter(v=>!section||v.sector===section):listing();
 $('total').textContent=mode==='vista'?q.length+' encuadres':q.length+' de 74 destinos';
 $('rows').innerHTML=q.length?q.map(mode==='vista'?shotRow:placeRow).join(''):press('data-action="clear"','Quitar filtros','row');
 if(mode==='plan')$('find').oninput=e=>{filter=e.target.value;listNow()};
 draw()
}
let avisoCsv='';
function plan(){
 const n=[...selection.values()].filter(Boolean).length;
 htmlB.innerHTML=heading('Propuesta de distribución','Localidades y destinos',
 '<p>47 localidades y 27 puntos de interés propuestos. Compara los tres emplazamientos de cada destino. La opción A es la recomendada.</p><div class="chips">'+
 key('city','Ciudad o cabecera')+key('pueblo','Pueblo o aldea')+key('point','Punto de interés')+key('station','Estación')+'</div><div class="space"></div>'+
 '<div class="action">'+press('data-action="csv"','Guardar CSV')+press('data-action="import"','Abrir selección','primary quiet')+(n?press('data-action="reset"','Restablecer A ('+n+')','primary quiet'):'')+'</div><div role="status" id="csvStatus" class="muted">'+E(avisoCsv)+'</div>')+filterHTML();listNow()
}
function detail(){
 const q=get(active),v=op(q,alt),a=!alt&&db.entradas[q.id],chosen=indexOf(q),ruta=v.clase==='lancha',altInfo=alt>0;
 const sel=vars.map((s,i)=>'<button data-variant="'+i+'" class="'+(i===alt?'current':'')+'" aria-pressed="'+(i===alt)+'" title="'+(i?'Alternativa':'Propuesta')+' '+s+'">'+s+(chosen===i?' ✓':'')+'</button>').join('');
 const nota=db.oleaje&&q.id==='L1219'&&alt<2?'Recomiendo B para una aldea compacta. Hay dos árboles en un radio de 16 m frente a once en A y se llega por una pista casi llana.':db.oleaje&&q.id==='L0088'&&alt!==1?'Mantendría A. La opción C acorta la llegada pero deja las ramas a unos 17 cm del centro.':altInfo?'Alternativa de terreno. Requiere comprobar a pie el acceso y los elementos cercanos.':ruta?'Acceso por agua. Se conserva el aislamiento del islote.':'El tramo naranja es el acceso corto desde la red más cercana. Sus márgenes se han comprobado sobre el mapa.';
 const foot=a?'<h2>Desde la carretera</h2><p class="muted">La línea turquesa propone la llegada a pie desde el borde del firme. '+(a.pendiente>16?'Hay un tramo de cuesta pronunciada. ':'')+'Pendiente calculada sobre el terreno, sin contar los tableros.</p>'+
 table([['Distancia a pie',dist(a.metros)],['Desnivel',num(a.desnivel,1)+' m'],['Por camino',num(a.por_camino)+' %'],['Pendiente máxima local',num(a.pendiente,1)+' %'],['Raíces a menos de 1,6 m',num(a.pies+a.arbustos)],...(a.paso_libre==null?[]:[['Distancia al tronco', (a.paso_libre>=8?'≥ 8':num(a.paso_libre,2))+' m'],['Distancia a ramas bajas',(a.ramaje>=8?'≥ 8':num(a.ramaje,2))+' m'],['Desnivel del arcén',num(a.borde_cm,1)+' cm']]),['Pasos sobre el tren',a.pasos.length]])+
 press('data-action="arrival"','Ver la llegada completa','primary quiet wide'):'';
 const extra=q.osm?'<p class="muted">Referencia de OpenStreetMap · '+E(q.etiqueta)+' · '+dist(v.delta)+' de desplazamiento. El cuadrado claro marca el punto original.</p>':'';
 let ar=[['Sector',pad(v.sector)],['Acceso',E(v.clase)],['Desnivel en 12 m',num(v.desnivel,2)+' m'],['Árboles a 8 m',v.arboles],['Agua próxima',dist(v.agua)],['Ferrocarril más cercano',dist(v.ferro)]];
 if(!ruta)ar.push(['Pendiente de acceso',num(v.pendiente,1)+' %']);
 if(!ruta&&v.paso_libre!=null){
  const holg=d=>d>=8?'≥ 8 m':num(d,2)+' m';
  ar.push(['Del acceso a las raíces',holg(v.raiz_min)],['Al tronco o la base',holg(v.paso_libre)],['Al ramaje bajo',holg(v.ramaje)]);
 }
 if(v.disco16)ar.push(['Árboles a 16 m',num(v.disco16.arboles)],['Desnivel en un radio de 16 m',num(v.disco16.pendiente_altura,2)+' m']);
 htmlB.innerHTML=goBack()+heading(E(q.tipo)+' · '+q.id,q.nombre,'<p>'+E(q.nota)+'</p><div class="options">'+sel+'</div><div class="note'+(altInfo?' caution':'')+'">'+nota+'</div>')+
 '<div class="section"><div class="action">'+(chosen!==alt?press('data-action="use"','Elegir '+vars[alt]):'<span class="primary">Elegida · '+vars[chosen]+'</span>')+press('data-action="compare"','Ver las tres','primary quiet')+press('data-action="access"','Acercar','primary quiet')+'</div>'+
 dataBox([[ruta?'En barca':dist(v.acceso),'Enlace corto'],[num(v.y,2)+' m','Altura del terreno']])+
 '<p class="em">'+pos(v.p)+'</p>'+table(ar)+extra+bajada(q.id,alt)+censoLocal(q.id,alt)+huellaLocal(q.id,alt)+foot+'<div class="space"></div>'+
 press('data-action="csv"','Descargar mis 74 elecciones','primary wide')+press('data-sector="'+v.sector+'"','Explorar el sector '+pad(v.sector),'primary quiet wide')+'</div>'
}
function sectorList(){
 htmlB.innerHTML=heading('4 × 4 · 3.072 m de lado','Recorrido por sectores','<p>Abre una cuadrícula para consultar sus caminos, vegetación, costas y vistas desde el suelo.</p>'+
 dataBox([[num(db.total.senda/1000,1)+' km','Sendas y enlaces'],[num(db.total.arce/1000,1)+' km','Bordes tratados'],[num(db.total.tras),'Ejemplares recolocados'],[num(db.total.veg),'Vegetación conservada']])+
 '<p class="muted">Los bordes se contabilizan por separado a ambos lados de la calzada.</p>')+
 ss.map(q=>legRow('#'+q.k,q.sector,dist(q.longitud_sendas_m)+' de sendas · '+num(q.bosque_km2,2)+' km² de bosque','<span class="num">'+pad(q.k)+'</span>')).join('')
}
function sectorDetail(){
 let v=ss[active-1],s=shots.filter(q=>q.sector===active),p=pins.filter(q=>op(q).sector===active),t=db.carga[active-1];
 const stat=dataBox([[dist(v.longitud_sendas_m),'Sendas y enlaces'],[dist(v.arcenes_m),'Bordes tratados'],[num(v.traslados),'Recolocaciones'],[num(t.vegetacion),'Ejemplares']]);
 htmlB.innerHTML=goBack('Los 16 sectores')+heading('Sector '+pad(active)+' de 16',v.sector,'<p>'+E(v.resumen)+'</p>'+stat+table([['Tierra',num(v.tierra_km2,3)+' km²'],['Bosque estimado',num(v.bosque_km2,2)+' km²'],['Humedal terrestre',num(v.humedal_km2,2)+' km²'],['Nodos del relieve ajustados',num(v.relieve)]])+
 '<p class="muted">Las áreas estimadas describen el sector de partida.</p><div class="action">'+press('data-action="heat"','Ver la carga','primary quiet')+press('data-sector="'+(active%16+1)+'"','Siguiente sector →')+'</div><h2>Desde el suelo</h2>')+
 s.map(shotRow).join('')+'<section class="section"><h2>Propuestas · '+p.length+'</h2>'+(p.length?'':'<p class="muted">Se conserva sin nuevos núcleos.</p>')+'</section>'+p.map(placeRow).join('')
}
function shotRow(q){
 let t=q.tomas[0];
 return legRow(q.id,q.titulo,'S'+pad(q.sector)+' · '+q.id+' · '+q.tomas.length+(q.tomas.length===1?' foto':' fotos'),'<img loading="lazy" src="'+t.thumb+'" alt="">')
}
const finales=roll.filter(t=>t.pin===db.pin);
function medida(t){
 const a=t.medida;
 let r=[['Cliente en memoria',num(a.ram,2)+' GiB'],['Servidor en memoria',num(a.server,2)+' GiB'],['Intervalo observado',num(a.s,2)+' s']];
 if(a.ritmo!=null)r.push(['Actualizaciones de juego',num(a.ritmo,1)+' / s'],['Duración de la traza',num(a.tramo,2)+' s']);
 return '<details class="med"><summary>Mediciones de la toma</summary><p>'+pos(a.p)+' · '+(t.pin===db.pin?'Paquete final':'Versión anterior')+'</p>'+table(r)+
 '<p class="muted">Mayor memoria residente entre el inicio y el final de esta pausa. '+(a.ritmo!=null?'La traza mide actualizaciones con el jugador quieto. Los FPS gráficos pueden diferir. ':'Sin traza de actividad del cliente. ')+(a.parcial?'Se usaron las 64 muestras contiguas de la primera página. ':'')+(a.cerrado?'':'El servidor de esta visita inicial agotó el plazo de cierre. Después se comprobó su parada y se liberó el turno.')+'</p></details>'
}
function photos(){
 htmlB.innerHTML=heading('DayZ · en primera persona','A pie de mapa','<p>'+shots.length+' encuadres en los 16 sectores. Las fotos están ordenadas por lugar, con la última primero. Las '+finales.length+' del paquete '+db.pin.slice(0,8)+' '+(db.costes?'muestran la última revisión de los brazos bajos y la costa.':'muestran el último ajuste del Pliussa.')+(db.oleaje?' En V30 a V34 puedes variar el nivel del agua sobre el perfil real.':'')+' Las anteriores conservan su versión. Las líneas cortas indican el punto exacto cuando se separan dos números.</p><div class="action">'+press('data-action="all"','Ver las '+roll.length+' fotos')+press('data-action="changes"','Comparar correcciones','primary quiet')+press('data-action="finales"','Último paquete · '+finales.length+' fotos','primary quiet')+'</div>')+filterHTML(true);listNow()
}
function shotDetail(){
 const q=get(active,shots);
 htmlB.innerHTML=goBack('Todos los encuadres')+heading('Sector '+pad(q.sector)+' · '+q.id,q.titulo,'<p>'+E(q.subtitulo)+'</p><p class="muted">'+pos(q.p)+'</p>')+
 '<div class="section">'+(db.oleaje?.fotos[q.id]?press('data-action="waves"','Comparar la orilla con el agua baja y alta','primary wide')+'<div style="height:14px"></div>':'')+q.tomas.map((t,i)=>'<button class="wide" data-open="'+i+'"><img class="photo" src="'+t.preview+'" alt="Ampliar '+E(q.titulo)+'"></button><p class="label">'+E(t.version)+' · '+t.pin.slice(0,8)+'</p><p>'+E(t.nota)+'</p>'+medida(t)+'<div class="space"></div>').join('')+
 press('data-action="enlarge"','Ampliar foto')+' '+press('data-sector="'+q.sector+'"','Ver sector','primary quiet')+'</div>'
}
const changes=shots.filter(q=>q.tomas.length>1).map(q=>roll.find(t=>t.id===q.id));
let film=roll,duo=false;
function earlier(){
 const q=film[photoNo],a=get(q.id,shots),prev=a.tomas[Number($('edition').value)];if(!prev)return;
 $('shotBefore').src=prev.full;$('shotBefore').alt=q.titulo+' · '+prev.version;$('oldNote').textContent=prev.nota;
 $('rawBefore').href=prev.full;$('rawBefore').download=prev.file
}
function pair(){
 const q=film[photoNo],all=get(q.id,shots).tomas;
 const both=duo&&all.length>1;
 $('twins').hidden=all.length<2;$('twins').textContent=both?'Una foto':'Comparar';
 $('twins').setAttribute('aria-pressed',String(both));$('pair').classList.toggle('dual',both);
 for(let k of ['compareLeft','latestNote','lastHeader'])$(k).hidden=!both;
 if(!both)return;
 const ids=all.map((t,i)=>i).filter(i=>all[i].file!==q.file);
 $('edition').innerHTML=ids.map(i=>'<option value="'+i+'">'+E(all[i].version)+' · '+all[i].pin.slice(0,8)+'</option>').join('');
 $('edition').value=String(q.file===all[0].file?ids.at(-1):ids[0]);
 $('lastName').textContent=q.version+' · '+q.pin.slice(0,8);$('latestNote').textContent=q.nota;
 $('caption').innerHTML='<b>'+q.id+' · '+E(q.titulo)+'</b><p>Mismo punto de interés. La posición de cámara puede variar entre visitas.</p>';
 earlier()
}
$('edition').onchange=earlier;
$('twins').onclick=()=>{duo=!duo;display(photoNo)};
$('viewer').addEventListener('close',()=>{duo=false});

function display(n,list=film){
 film=list;photoNo=(n+film.length)%film.length;const q=film[photoNo];
 $('shot').src=q.full;$('shot').alt=q.titulo+' · '+q.version;$('count').textContent=(photoNo+1)+' / '+film.length;
 $('caption').innerHTML='<b>'+q.id+' · '+E(q.titulo)+' · '+E(q.version)+' · '+q.pin.slice(0,8)+'</b><p>'+E(q.nota)+'</p>';
 pair();$('raw').href=q.full;$('raw').download=q.file;if(!$('viewer').open)$('viewer').showModal()
}
function choiceCSV(){
 const cols=['ID','Nombre','Categoría','Elegida','Sector','X','Y','Z','Acceso','Enlace X','Enlace Z','Metros','Orientación','Nota','Paquete'];
 const fields=[cols,...pins.map(q=>{const a=op(q);return [q.id,q.nombre,q.tipo,vars[indexOf(q)],a.sector,...[a.p[0],a.y,a.p[1]],a.clase,...a.enlace,a.acceso,a.clase==='lancha'?'':a.orientacion,q.nota,db.pin]})];
 const bytes=fields.map(a=>a.map(v=>'"'+(typeof v==='number'?String(v).replace('.',','):String(v).replaceAll('"','""'))+'"').join(';')).join('\r\n');
 const a=document.createElement('a');const u=URL.createObjectURL(new Blob(['\ufeff'+bytes+'\r\n'],{type:'text/csv;charset=utf-8'}));a.href=u;a.download='Baltic-seleccion.csv';a.click();setTimeout(()=>URL.revokeObjectURL(u),2000)
}
function leerSeleccion(text){
 const lineas=text.replace(/^\uFEFF/,'').trimEnd().split(/\r?\n/);
 function fila(s){
  const campos=[];let dentro=false,campo='';
  for(let i=0;i<s.length;i++){
   const c=s[i];
   if(c==='"'){
    if(dentro && s[i+1]==='"'){campo+='"';i++}
    else dentro=!dentro
   }else if(c===';'&&!dentro){campos.push(campo);campo=''}
   else campo+=c
  }
  if(dentro)throw Error('Hay una fila incompleta.');
  campos.push(campo);return campos
 }
 const claves=fila(lineas.shift()).map(a=>a.trim().toLowerCase()),[ii,iv,ih]=['id','elegida','paquete'].map(a=>claves.indexOf(a));
 if([ii,iv,ih].includes(-1)||new Set(claves).size!==claves.length)throw Error('Usa un CSV de selección con ID, Elegida y Paquete.');
 if(lineas.length!==pins.length)throw Error('Se necesitan los 74 destinos del atlas.');
 const resultado=new Map();let origen;
 for(const linea of lineas){
  const r=fila(linea),id=r[ii]?.trim(),v=vars.indexOf(r[iv]?.trim().toUpperCase());
  if(r.length!==claves.length||!get(id)||resultado.has(id)||v===-1)throw Error('Revisa los ID y las opciones A, B y C.');
  const serie=r[ih]?.trim();
  if(!serie||(serie!==db.pin&&serie!==db.anterior)||(origen&&origen!==serie))throw Error('La selección pertenece a otra versión del mapa.');
  origen=serie;
  resultado.set(id,v)
 }
 return resultado
}
$('openCsv').onchange=async e=>{
 const archivo=e.target.files[0];e.target.value='';if(!archivo)return;
 try{
  if(archivo.size>1024*1024)throw Error('Elige el CSV pequeño que exporta el atlas.');
  const nuevas=leerSeleccion(await archivo.text());
  selection.clear();for(const [id,v]of nuevas)selection.set(id,v);
  const recuento=vars.map((s,i)=>s+' · '+[...nuevas.values()].filter(v=>v===i).length);
  avisoCsv='Selección abierta. '+recuento.join('   /   ')
 }catch(error){avisoCsv=error.message+' Se conserva tu selección.'}
 if(mode==='plan'&&active===null)panel();else draw()
};
function heat(){
 const p=db.matrices[metric],mx=Math.max(...p),veg=metric==='vegetacion';
 let i=spot==null?p.indexOf(mx):spot,z=spot==null?'Área de mayor carga':'Celda seleccionada',q=[(i%96)*128+64,M-128*Math.floor(i/96)-64];
 const name=sectName(sectorOf(q));
 const t=metric==='vegetacion'?'Ejemplares de vegetación':'Caras de vegetación';
 const bars=db.carga.map(v=>veg?v.maximo:v.modelo_alto).sort((a,b)=>b[metric]-a[metric]);
 const m=db.medidas,[bal,ch]=m.comparativa;
 const closest=roll.filter(t=>t.medida.ritmo!=null).map(t=>({t,d:Math.hypot(t.medida.p[0]-q[0],t.medida.p[1]-q[1])})).sort((a,b)=>a.d-b.d)[0];
 const u=closest.t;
 const cerca='<p class="muted">La traza más cercana se tomó a '+dist(closest.d)+' del centro de la celda, en '+E(u.titulo)+' · '+u.pin.slice(0,8)+'.</p>'+press('data-key="'+u.id+'"','Ver '+u.id+' y sus mediciones','primary quiet wide');
 const comp='<details class="med"><summary>Baltic frente a Chernarus</summary><p>Vegetación en celdas de 256 × 256 m, contando el agua en ambos mapas. En cada fila se muestra Baltic primero y Chernarus después.</p>'+table(['Mediana','Percentil 95','Máximo'].map((h,i)=>[h,num(bal[i],1)+' / '+num(ch[i],1)]))+'<p class="muted">Baltic tiene más bosque continuo y picos menores en este recuento. Los modelos y las poblaciones son distintos. Es una comparación de densidad.</p></details>';
 htmlB.innerHTML=heading('Celdas de 128 × 128 m','Carga del mapa',
 '<div class="options"><button data-metric="vegetacion" class="'+(veg?'current':'')+'">Ejemplares</button><button data-metric="caras_cerca" class="'+(!veg?'current':'')+'">Geometría</button></div><div class="statsmall"><b>'+t+'</b><span>por celda</span></div><div class="gradient"></div><div class="statsmall"><span>0</span><span>'+num(mx)+'</span></div>'+
 '<p class="muted">Pulsa sobre una celda. La geometría suma las caras del nivel de detalle más cercano antes de ocultar objetos. El color representa carga potencial. La cuadrícula utiliza el centro del modelo. En '+num(db.total.borde)+' ejemplares del borde el centro cae fuera del mundo, y se excluye del recuento por celda. La capa de vegetación de cerca toma las raíces situadas dentro del terreno.</p>'+
 '<h2>'+z+'</h2><p>'+name+'<br>'+pos(q)+'</p>'+table([['Vegetación',num(db.matrices.vegetacion[i])],['Caras cercanas',num(db.matrices.caras_cerca[i])],['Caras lejanas',num(db.matrices.caras_lejos[i])]])+
 press('data-cell="'+i+'"','Centrar la celda','primary quiet wide')+
 cerca+comp+'<h2>'+(db.costes?'Última visita al mapa':'Medidas en el Pliussa')+'</h2><p class="muted">'+E(m.texto)+'</p>'+table([['Cliente · máximo observado',num(m.cliente,2)+' GiB'],['Servidor · máximo observado',num(m.servidor,2)+' GiB'],['Materiales de suelo',num(4775)+' → '+num(1024)]])+
 '<p class="muted">'+(db.costes?'':'Las dos paradas corresponden al Pliussa. ')+'La memoria es el conjunto residente de cada proceso en el portátil. Faltan FPS gráficos y carga multijugador.</p><h2>Máximo de cada sector</h2>')+
 bars.map(a=>{let k=sectorOf([a.x,a.z]),i=Math.floor((M-a.z)/128)*96+Math.floor(a.x/128);
 return '<button class="row" data-cell="'+i+'"><span class="grow"><b>'+sectName(k)+'</b><span class="rating"><i style="width:'+100*a[metric]/mx+'%"></i></span><small>'+num(a[metric])+(veg?' ejemplares':' caras')+'</small></span>›</button>'}).join('')
}
function panel(top=true){
 for(const b of $('nav').querySelectorAll('button'))b.setAttribute('aria-pressed',String(b.dataset.mode===mode));
 if(mode==='plan')active==null?plan():detail();
 if(mode==='sector')active==null?sectorList():sectorDetail();
 if(mode==='carga')heat();
 if(mode==='vista')active==null?photos():shotDetail();
 if(top){htmlB.scrollTop=0;if(isMobile())window.scrollTo(0,0)}
 draw()
}
function switching(next,keep=false){
 mode=next;active=null;spot=null;filter='';kind='';section=0;scrollList=0;if(!keep)home();panel()
}
function locationView(q){
 const p=[q.p,...q.variantes.map(k=>k.p)];if(q.osm)p.push(q.ref);for(const v of [q,...q.variantes])if(v.clase!=='lancha')p.push(v.enlace);
 fit(p,170)
}
function choose(k){
 if(active===null&&(mode==='plan'||mode==='vista'))scrollList=htmlB.scrollTop;
 $('tooltip').hidden=true;
 if(k[0]==='#'){mode='sector';active=Number(k.slice(1));change(centre(active),3.7)}
 else if(k[0]==='@'){alt=Number(k[1]);const o=op(get(active),alt);if(!clip(mapPoint(o.p)))locationView(get(active))}
 else if(k[0]==='V'){
  mode='vista';active=k;const t=get(k,shots);change(t.p,6.6)
 }else if(k[0]==='t'){
  const e=net.estaciones[+k.slice(1)];change(e.p,12);mode='sector';active=sectorOf(e.p);
  panel();const h=document.createElement('p');h.className='note';h.textContent='Estación de '+e.nombre+' · '+e.linea+' · '+pos(e.p);htmlB.querySelector('h1').after(h);return
 }else if(get(k)){
  if(mode!=='plan'){filter=kind='';section=0}
  mode='plan';active=k;const q=get(k);alt=indexOf(q);locationView(q)
 }else return;
 panel()
}
function loadCell(i,magnify=false){
 spot=clamp(i,0,96*96-1);
 if(magnify)change([(spot%96+.5)*128,M-(Math.floor(spot/96)+.5)*128],12);
 panel()
}
$('nav').onclick=e=>{const b=e.target.closest('button');if(b)switching(b.dataset.mode)};
htmlB.onchange=e=>{
 if(e.target.id!=='where'&&e.target.id!=='kind')return;
 if(e.target.id==='kind')kind=e.target.value;
 if(e.target.id==='where'){
  section=Number(e.target.value);
  if(section)change(centre(section),3.53);else home()
 }
 listNow()
};
htmlB.onclick=e=>{
 const b=e.target.closest('button');if(!b)return;
 const d=b.dataset;
 if(d.key)return choose(d.key);
 if(d.variant)return choose('@'+d.variant);
 if(d.sector)return choose('#'+d.sector);
 if(d.cell)return loadCell(Number(d.cell),true);
 if(d.metric){metric=d.metric;spot=null;panel();return}
 if(d.open){display(roll.findIndex(q=>q.id===active)+Number(d.open),roll);return}
 const q=get(active);
 switch(d.action){
 case 'clear':filter=kind='';section=0;panel();home();break;
 case 'back':active=null;panel();htmlB.scrollTop=scrollList;if(mode==='sector'||!section)home();else change(centre(section),3.55);break;
 case 'import':$('openCsv').click();break;
 case 'reset':selection.clear();avisoCsv='';panel();break;
 case 'use':selection.set(active,alt);avisoCsv='';panel(false);break;
 case 'woods':{setting.copas=true;document.querySelector('[data-layer="copas"]').checked=true;change(op(q,alt).p,80);break}
 case 'access':{const k=op(q,alt);fit(k.clase==='lancha'?[k.p]:[k.p,k.enlace],64);break}
 case 'shore':{const r=db.bajadas[active];if(r&&!alt)fit([...r.plano,r.agua,r.fin],106);break}
 case 'arrival':fit(db.entradas[active].p,180);break;
 case 'compare':locationView(q);break;
 case 'csv':choiceCSV();break;
 case 'all':duo=false;display(0,roll);break;
 case 'finales':duo=false;display(0,finales);break;
 case 'changes':duo=true;display(0,changes);break;
 case 'waves':orilla(active);break;
 case 'enlarge':display(roll.findIndex(q=>q.id===active),roll);break;
 case 'heat':{const s=active;mode='carga';active=null;const m=db.carga[s-1],z=metric==='vegetacion'?m.maximo:m.modelo_alto;change(centre(s),3.6);loadCell(Math.floor((M-z.z)/128)*96+Math.floor(z.x/128));break}
 }
};
function layersVisible(open){$('layerbox').hidden=!open;$('toggle').setAttribute('aria-expanded',String(open))}
$('layerbox').innerHTML=Object.entries(layers).map(([k,v])=>'<label><input type="checkbox" data-layer="'+k+'" '+(setting[k]?'checked':'')+'>'+v+'</label>').join('');
$('layerbox').onchange=e=>{let k=e.target.dataset.layer;setting[k]=e.target.checked;if(k==='copas'&&setting[k]&&scale<1.4)change(focus,1.8/base);if(k==='pistas'&&setting[k]&&zoom<2.7)change(focus,3.2);if(k==='caminos'&&setting[k]&&zoom<1.45)change(focus,1.8);draw()};
$('toggle').onclick=()=>layersVisible($('layerbox').hidden);
document.addEventListener('pointerdown',e=>{if(!e.target.closest('#tools'))layersVisible(false)});
$('plus').onclick=()=>zoomOn(zoom*1.6);$('minus').onclick=()=>zoomOn(zoom/1.6);$('home').onclick=home;
$('help').onclick=()=>$('info').showModal();$('hash').textContent=db.pin.slice(0,12);
$('next').onclick=()=>display(photoNo+1);$('prev').onclick=()=>display(photoNo-1);$('end').onclick=()=>$('viewer').close();
document.addEventListener('keydown',e=>{
 if(e.key==='Escape')layersVisible(false);
 if($('viewer').open){
  if(e.target===$('edition'))return;
  if(e.key==='ArrowRight')display(photoNo+1);
  if(e.key==='ArrowLeft')display(photoNo-1);
  return
 }
 if(document.activeElement!==cv)return;
 const z={ArrowRight:[1,0],ArrowLeft:[-1,0],ArrowUp:[0,1],ArrowDown:[0,-1]}[e.key];
 if(z){e.preventDefault();change([focus[0]+z[0]*80/scale,focus[1]+z[1]*80/scale],zoom)}
 if(e.key==='+'||e.key==='=')zoomOn(zoom*1.6);
 if(e.key==='-')zoomOn(zoom/1.6);
 if(e.key==='Home')home()
});
const local=e=>{const b=cv.getBoundingClientRect();return [e.clientX-b.left,e.clientY-b.top]};
const inside=q=>q[0]>0&&q[0]<M&&q[1]>0&&q[1]<M;
function near(p){
 let match=null,score=Infinity;
 for(let i=marks.length-1;i>=0;i--){
  const m=marks[i],dist=Math.hypot(p[0]-m.p[0],p[1]-m.p[1]);
  if(dist<m.r+6&&dist<score){score=dist;match=m}
 }
 return match
}
function cell(q){return Math.floor((M-q[1])/128)*96+Math.floor(q[0]/128)}
function hover(p){
 const q=world(...p),tip=$('tooltip'),m=near(p);
 $('xpos').textContent=inside(q)?'X '+num(Math.round(q[0]))+' · Z '+num(Math.round(q[1])):'Norte arriba';
 let txt=m?.label;
 if(mode==='carga'&&inside(q))txt=num(db.matrices[metric][cell(q)])+(metric==='vegetacion'?' ejemplares':' caras');
 tip.hidden=!txt;cv.style.cursor=txt||mode==='sector'&&inside(q)?'pointer':'grab';
 if(txt){tip.textContent=txt;tip.style.left=clamp(p[0]+12,5,width-tip.offsetWidth-6)+'px';tip.style.top=Math.max(2,p[1]-40)+'px'}
}
function tap(p){
 const q=world(...p),m=near(p);
 if(mode==='carga'&&inside(q)){loadCell(cell(q));return}
 if(m){choose(m.key);return}
 if(mode==='sector'&&inside(q)){choose('#'+sectorOf(q));return}
 if(inside(q))hover(p)
}
const down=new Map();
let moved=false,start=null;
function touch(){
 const all=Array.from(down.values());if(!all.length)return null;
 const [a,b]=all;return b?[(a[0]+b[0])/2,(a[1]+b[1])/2,Math.max(1,Math.hypot(a[0]-b[0],a[1]-b[1]))]:[a[0],a[1],1]
}
cv.onpointerdown=e=>{
 if(e.button!==0)return;cv.setPointerCapture(e.pointerId);down.set(e.pointerId,local(e));start=touch();moved=down.size>1;$('tooltip').hidden=true
};
cv.onpointermove=e=>{
 const p=local(e);
 if(!down.has(e.pointerId)){if(!down.size&&e.pointerType!=='touch')hover(p);return}
 const old=touch();down.set(e.pointerId,p);const cur=touch();
 if(Math.hypot(start[0]-cur[0],start[1]-cur[1])>4)moved=true;
 if(!moved)return;
 const g=world(...old);zoom=clamp(zoom*cur[2]/old[2],1,80);scale=base*zoom;
 change([g[0]-(cur[0]-width*.5)/scale,g[1]+(cur[1]-height*.5)/scale],zoom)
};
cv.onpointerup=e=>{
 if(down.has(e.pointerId)&&!moved&&down.size===1)tap(local(e));
 down.delete(e.pointerId);start=touch()
};
cv.onlostpointercapture=cv.onpointercancel=e=>{down.delete(e.pointerId);start=touch()};
cv.onpointerleave=()=>{$('tooltip').hidden=true;$('xpos').textContent='Norte arriba'};
cv.onwheel=e=>{e.preventDefault();zoomOn(zoom*Math.exp(-clamp(e.deltaY,-220,220)*.0029),...local(e))};
cv.ondblclick=e=>{if(!near(local(e)))zoomOn(zoom*1.85,...local(e))};
bg.onload=draw;bg.src=db.fondo;resize();panel();new ResizeObserver(resize).observe(cv);
