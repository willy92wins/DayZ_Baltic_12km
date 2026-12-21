"""Perfiles medidos en los solares. El origen, los pasos y el relieve son los del encargo, comprobados contra el WRP."""
from fichas_n import *
from area_n import zona_alturas,cot
from mapa_n import OTROS
def sistema(nativo):
 z=T/nativo
 wr=read(z/'wrp.json');h=zona_alturas(read(z/'seleccion.json'))
 assert code(h.tobytes())==wr['alturas']
 from paquete_n import cargar_w
 a=cargar_w(nativo)
 assert code(a.buf)==wr['wrp'] and np.array_equal(a.h,h)
 return wr,h
def guias():
 zz={}
 with zipfile.ZipFile(ANT/'Encargos-Baltic.zip')as z:
  for k in VIEJOS:
   p,=[t for t in z.namelist()if t.endswith(k+'/Solar.obj')]
   zz[k]=z.read(p)
 for k in NUEVOS:zz[k]=(SOLARES/k/'Solar.obj').read_bytes()
 return zz
def leer_malla(txt):
 lines=txt.decode('utf-8-sig').splitlines()
 v=np.array([[float(a) for a in t.split()[1:]] for t in lines if t.startswith('v ')])
 f=np.array([[int(a)-1 for a in t.split()[1:]] for t in lines if t.startswith('f ')])
 assert v.shape==(93,3) and f.shape==(134,3) and f[:128].min()==0 and f[:128].max()==80
 return v[:81],f[:128]
def locales(d,h):
 p=np.asarray(d['p']);r=np.asarray([d['eje_este'],d['eje_fondo']])
 assert np.allclose(r@r.T,np.eye(2),atol=1.e-7)and abs(np.linalg.det(r)-1)<1.e-7
 def terreno(q):return cot(np.atleast_2d(q)@r+p,h)-d['cota']
 return terreno,r,p
def exacto(d,ob,h):
 id=d['ref'];a=d['ancho']/2;l=d['fondo']/2
 marcas=[[-a,-l],[a,-l],[a,l],[-a,l]]
 v,f=leer_malla(ob);g=v[:,::2]
 pol=sh.Polygon(marcas)
 t,r,p=locales(d,h)
 # La guía redondea a micras. Recuperar la cuadrícula original, luego recortar cada triángulo a la parcela.
 xy=g@r+p;exacta=np.rint(xy/6)*6
 assert abs(xy-exacta).max()<2e-6
 g=(exacta-p)@r.T
 assert abs(t(g)-v[:,1]).max()<3.e-6
 assert abs(t(g[f].mean(axis=1))-v[f,1].mean(axis=1)).max()<3.e-6
 base=sh.polygons(g[f]);c=sh.intersection(base,pol)
 assert abs(sum(sh.area(c))-pol.area)<1.e-6
 todos=sh.get_coordinates(c);niv=t(todos)
 def xyh(i):return [*todos[i],niv[i]]
 def seccion(u,w):
  pl=sh.LineString([u,w]);q=sh.get_coordinates(sh.intersection(base,pl))
  q=np.unique(np.round(q,9),axis=0)
  assert len(q)>=2 and abs(sh.length(sh.unary_union(sh.intersection(base,pl)))-pl.length)<1.e-6
  eje=(np.array(w)-u)/pl.length
  s=(q-u)@eje
  idx=np.argsort(s);y=t(q)
  medidas=np.linspace(0,pl.length,73)
  assert np.max(abs(np.interp(medidas,s[idx],y[idx])-t(u+medidas[:,None]*eje)))<2e-6
  return np.stack((s[idx],y[idx]),axis=1)
 caras=[]
 for i,j,txt in ((0,1,'Frente · −Z'),(3,2,'Fondo · +Z'),(0,3,'Lateral · −X'),(1,2,'Lateral · +X')):
  linea=seccion(marcas[i],marcas[j]);caras.append(dict(titulo=txt,perfil=linea.tolist()))
 paso=[]
 for j,s in enumerate(d['soleras']):
  x,y,z=s['centro'];u=s['ancho']/2;gr=id=='GR01'
  lado=j+(2 if gr else 0);fr=caras[lado]
  mid=(z+l if gr else x+a)
  r0=np.array([0,u]if gr else [u,0])
  q=np.array([x,z]);alt=seccion(q-r0,q+r0)
  perfil=np.array(fr['perfil'])
  assert abs(np.interp(mid,perfil[:,0],perfil[:,1])-y)<2.e-6
  assert abs(alt[0,0])<1e-7 and abs(alt[-1,0]-2*u)<1e-7
  assert abs(y+s['desnivel'])<1.e-6 and np.allclose(np.interp(alt[:,0]-u+mid,perfil[:,0],perfil[:,1]),alt[:,1],atol=2e-6)
  assert 0<mid-u<mid+u<perfil[-1,0]+1e-6
  paso.append(dict(lado=lado,pos=mid,nombre=s['nombre'],centro=s['centro'],ancho=s['ancho'],jambas=alt[[0,-1],1].tolist(),cotas=alt.tolist()))
 local=next((k for k,o in OTROS.items()if o==id),K.get(d['k'],d['k']))
 return dict(id=id,ciudad=d['ciudad'],titulo=d['nombre'],fase=fase(id),zona=local,ancho=2*a,fondo=2*l,alto=d.get('altura_propuesta',1.45 if id=='GR01'else 1.55),giro=d['giro'],origen=d['origen'],resguardo=d['retiro'],pasos=paso,lados=caras,bajo=xyh(np.argmin(niv)),altoT=xyh(np.argmax(niv)),guia=code(ob))
def perfiles(nativo):
 wr,h=sistema(nativo)
 tabla=leer_fichas();geo=guias();sitios={}
 for k in [*VIEJOS,*NUEVOS]:
  d=tabla[k];inf=exacto(d,geo[k],h)
  sitios[k]=inf
  print(k,inf['zona'],'extremos',*np.round([inf['bajo'][2],inf['altoT'][2]],4),'delta mm',*np.round(1000*(np.array([inf['bajo'][2],inf['altoT'][2]])+d['cota']-np.array([d['min'],d['max']])),2),'umbral',*[np.round(np.array(a['jambas'])*100,1).tolist()for a in inf['pasos']])
 return dict(mundo=wr['wrp'],alturas=wr['alturas'],solares=sitios)
def publicar(nativo,sub):
 carpeta=OUT if sub=='publico'else T/sub
 todos=perfiles(nativo)
 assert len(todos['solares'])==14
 save(carpeta/'Perfiles.json',todos)
 with zipfile.ZipFile(ANT/'Encargos-Baltic.zip')as z:
  for k in VIEJOS:
   for file in ('Solar.obj','Solar.mtl','Encargo.md','Solar.json'):
    ruta,=[f for f in z.namelist()if f.endswith(k+'/'+file)]
    outdata(carpeta/'En-curso'/k/file,z.read(ruta))
 b=HTML.replace('DATOS_IMPLANTACION',json.dumps(todos,ensure_ascii=False,separators=(',',':'))).encode()
 outdata(carpeta/'Encaje.html',b)
 print(code(b),len(b))
HTML=r'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Baltic · Encaje de los solares</title>
<style>
*{box-sizing:border-box}html{--fg:#183532;--bg:#f4f3ec;--ln:#cdd3c6;--te:#16665c;--ox:#a53e16;--pf:#425c54;font:16px/1.45 "Segoe UI",sans-serif;background:var(--bg);color:var(--fg)}
body,h1,h2,h3,p{margin:0}header{background:#193834;color:#fff;border-top:5px solid #c77743}
header>div,main{max-width:1270px;margin:auto;padding:17px 30px}
header>div,.fila{display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap}
a{color:inherit;text-underline-offset:4px}header small,.tag{font-size:12px;letter-spacing:1.55px;font-weight:700;text-transform:uppercase}nav{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:14px}
button,input,select{font:inherit;color:inherit}button,select{padding:9px 13px;border:1px solid #aebfae;background:#fffef9;border-radius:4px;text-align:left;cursor:pointer}select{font-size:17px;font-weight:600;max-width:100%}button[aria-pressed=true]{color:white;background:var(--te);border-color:var(--te)}
button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible{outline:3px solid #e07f46;outline-offset:3px}button:hover,select:hover{border-color:var(--te)}
main{padding-top:27px}.tag{color:var(--te)}h1{font:500 clamp(31px,3.8vw,48px)/1.1 Georgia,serif;letter-spacing:-.7px;margin:9px 0}
#datos{color:var(--pf);font-variant-numeric:tabular-nums;margin:10px 0 24px}
.cuerpo{display:grid;grid-template-columns:37% 1fr;gap:16px;align-items:stretch}
section{padding:19px 21px;background:#fffef9;border:1px solid var(--ln);border-radius:8px;min-width:0}
svg{display:block;width:100%;height:auto;overflow:visible}h2{font-size:20px;letter-spacing:-.2px;font-weight:620;line-height:1.26}h3{font-size:16px}select option{font-size:15px}
#lados{display:flex;gap:5px;flex-wrap:wrap;margin:15px 0 18px}#lados button{font-size:14px;padding:8px 12px}
#planta{margin:17px auto 15px;max-width:460px}#planta g[data-l],#perfil g[data-p],#perfil{cursor:pointer}
#perfil{touch-action:pan-y}#borde{margin:0 12px;height:7px;display:flex;justify-content:center;align-items:center}input{width:100%;accent-color:var(--te);cursor:ew-resize}
#lectura{margin:16px 0 0;background:#f1f3eb;padding:10px 15px;font-variant-numeric:tabular-nums;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:4px 12px;border-left:3px solid var(--te)}
#lectura small{font-size:14px}.ayuda{font-size:14px;color:var(--pf);margin:10px 0 0}
.puertas{margin:14px 0 0;display:grid;grid-template-columns:1fr 1fr;gap:10px}.puertas button{font-size:15px;padding:12px 15px;border:1px solid #c5cfc0;border-top:3px solid var(--te)}.puertas #puertaA{border-top-color:var(--ox)}.puertas strong{display:block;font-size:17px;margin-bottom:4px}.puertas span{display:block;font-size:14px;color:var(--pf);margin-top:5px}.puertas button:hover{background:#eef1e8}
#extremo{font-size:16px;color:var(--fg);margin:8px 0 12px}#extremo b{color:var(--te)}
p#uso{line-height:1.56;margin-top:12px;color:var(--pf)}
footer{margin:19px 0 12px;font-size:14px;color:var(--pf)}#enlaces{margin-top:20px;color:var(--te);font-weight:600}
@media(max-width:980px){header>div,main{padding:16px 14px}section{padding:14px 15px}.cuerpo{grid-template-columns:34% 1fr;gap:10px}#lados button{font-size:13px;padding:7px 8px}.puertas{gap:7px}.puertas button{padding:9px}}
@media(max-width:790px){.cuerpo{grid-template-columns:1fr}#planta{max-width:370px;margin:10px auto}button,select{min-height:44px}.fila{gap:8px}#datos{margin-bottom:16px}#lectura{padding:9px 10px}.puertas{margin-top:10px}#lados{margin:12px 0}.puertas strong{font-size:16px}#enlaces{margin:14px 0 0}}
@media(max-width:480px){.puertas{grid-template-columns:1fr}.cuerpo{gap:13px}#lados button{flex:1 1 43%;text-align:center}section{padding:14px 12px}header nav{gap:10px;font-size:13px}}
</style>
<header><div><small>Baltic &nbsp; / &nbsp; Guía de modelado</small><nav><a href="Umbrales.html" id="umbrales">Guías de entrada ↗</a><a href="Pendientes.html">Ver encargos</a><a href="Mapa.html" id="mapa">Situar en el mapa ↗</a></nav></div></header>
<main><div class="fila"><span class="tag" id="fase"></span><select id="solar" aria-label="Cambiar solar"></select></div>
<h1 id="titulo"></h1><p id="datos"></p>
<div class="cuerpo">
<section><div class="fila"><h2>Planta local</h2><small>Y es la altura</small></div>
<svg id="planta" viewBox="0 0 420 300" role="img" aria-label="Envolvente y entradas del modelo, con el lado elegido destacado"></svg>
<p id="extremo"></p><p id="uso"></p><nav id="enlaces"></nav></section>
<section><div class="fila"><h2 id="nombre">Sección del borde</h2><span class="tag">Cotas en cm</span></div>
<div id="lados"></div>
<svg id="perfil" role="img" aria-label="Perfil del terreno a lo largo del borde elegido"></svg><div id="borde"><input id="punto" aria-label="Posición en la sección" type="range" min="0" max="1" step="any"></div>
<output id="lectura" for="punto"></output>
<p class="ayuda">Mueve el cursor por el perfil o usa las flechas del control. Las alturas están ampliadas para ver el encuentro con el suelo.</p>
<div class="puertas"><button id="puertaA"></button><button id="puertaB"></button></div>
</section>
</div>
<footer id="nota"></footer></main>
<script>
const origen=DATOS_IMPLANTACION, reg=origen.solares, $=k=>document.getElementById(k)
const fmt=(x,n=2)=>(Math.abs(x)<.5*Math.pow(.1,n)?0:x).toFixed(n).replace('.',','), ncm=x=>fmt(100*x,1)+' cm',xx=(a,b)=>a.map(v=>fmt(v,b)).join(' / ')
const fg='#193834',te='#116357',ox='#a53b15',pf='#49655d',clr=['#b0421a','#1a5f83']
function L(x,y,u,v,c,w=1,line=''){return '<path d="M'+x+' '+y+' L'+u+' '+v+'" stroke="'+c+'" stroke-width="'+w+'" '+line+'/>'}
function T(x,y,t,col=fg,size=15,align='middle',bold=500){return '<text x="'+x+'" y="'+y+'" text-anchor="'+align+'" fill="'+col+'" style="font-size:'+size+'px;font-weight:'+bold+'">'+t+'</text>'}
function R(x,y,w,h,c){return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>'}
const datos=$('solar')
for(let [id,d]of Object.entries(reg)){let op=document.createElement('option');op.textContent=id+' · '+d.ciudad;op.value=id;datos.append(op)}
let d,lado,metros,leer,entrada=$('punto')
function planta(){
 const a=d.ancho,b=d.fondo,c=d.resguardo,s=Math.min(334/(a+2*c),221/(b+2*c)),X=x=>210+x*s,Y=z=>148-z*s
 const x0=X(-a/2),x1=X(a/2),y0=Y(b/2),y1=Y(-b/2)
 let v=R(0,0,420,300,'#f3f2e9')+R(x0-s*c,y0-s*c,s*(a+2*c),s*(b+2*c),'#dbe6d6')+R(x0,y0,s*a,s*b,'#fffdf5')
 for(let x=Math.ceil(-a/4);x<=Math.floor(a/4);x++)v+=L(X(2*x),y0,X(2*x),y1,'#e1e4d7')
 for(let z=Math.ceil(-b/4);z<=Math.floor(b/4);z++)v+=L(x0,Y(2*z),x1,Y(2*z),'#e1e4d7')
 if(d.id==='GR01')v+=R(x0,Y(1.6),a*s,3.2*s,'#d7eae9')
 if(d.id==='AL01')v+=R(X(-.65),y0,1.3*s,b*s,'#d7eae9')
 let lados=[[x0,y1,x1,y1],[x0,y0,x1,y0],[x0,y1,x0,y0],[x1,y1,x1,y0]]
 for(let [i,e]of lados.entries())v+='<g data-l="'+i+'"><title>'+d.lados[i].titulo+'</title>'+L(...e,i===lado?te:'#819184',i===lado?5:1.6)+L(...e,'transparent',20)+'</g>'
 d.pasos.forEach((g,i)=>{
  let x=X(g.centro[0]),y=Y(g.centro[2]),aa=s*g.ancho/2,dx=(g.lado===2?-1:g.lado===3?1:0),dy=(g.lado===0?1:g.lado===1?-1:0)
  v+='<g data-l="'+g.lado+'">'+L(x-aa*Math.abs(dy),y-aa*Math.abs(dx),x+aa*Math.abs(dy),y+aa*Math.abs(dx),clr[i],8)
  let cx=x+dx*18,cy=y+dy*18;v+='<circle cx="'+cx+'" cy="'+cy+'" r="13" fill="'+clr[i]+'"/>'+T(cx,cy+5,'AB'[i],'white',15,'middle',700)+'</g>'
 })
 v+=L(202,148,218,148,fg,1.6)+L(210,140,210,156,fg,1.6)+T(210,23,'+Z   ↑',te,16)+T(210,289,'Frente   −Z',fg,16)
 v+=T(10,22,'−X',fg,15,'start')+T(410,22,'+X',fg,15,'end')
 $('planta').innerHTML=v;$('planta').querySelectorAll('[data-l]').forEach(g=>g.onclick=()=>elegir(+g.dataset.l))
}
function interp(h,m){
 for(let i=1;i<h.length;i++){
  if(m<=h[i][0]+1e-8){
   let [x,y]=h[i-1],[x1,y1]=h[i]
   if(x1-x<1.e-7)return y
   return y+(y1-y)*(m-x)/(x1-x)
  }
 }
 return h.at(-1)[1]
}
function perfil(){
 let el=$('perfil'),w=Math.max(254,Math.floor(el.getBoundingClientRect().width)),h=w<420?213:229
 const a=41,b=w-14,top=31,base=h-30,q=d.lados[lado].perfil,long=q.at(-1)[0],X=m=>a+(b-a)*m/long
 let ys=d.lados.flatMap(e=>e.perfil.map(p=>p[1]*100)),min=Math.min(0,...ys),max=Math.max(0,...ys),r=max-min,
 paso=r>=46?15:r>=22?10:r>=11?5:r>=5?2.5:2,lo=Math.floor((min-.1)/paso)*paso,hi=max>.02?Math.ceil(max/paso)*paso:0
 const Y=cm=>top+(base-top)*(hi-cm)/(hi-lo)
 el.setAttribute('viewBox','0 0 '+w+' '+h)
 let v=R(a,top,b-a,base-top,'#f1f3eb')
 for(let z=lo;z<=hi;z+=paso){
  let y=Y(z);v+=L(a,y,b,y,'#bfc9bf',1)+T(a-7,y+4,fmt(z,z%1===0?0:1),pf,12,'end')
 }
 v+='<path d="M'+a+' '+base+' '+q.map(e=>'L'+X(e[0])+' '+Y(e[1]*100)).join(' ')+' L'+b+' '+base+' Z" fill="#dec598" opacity=".8"/>'
 let su=d.id==='AL01'||d.id==='GR01'?'Y = 0':'Suelo · Y = 0'
 v+=L(a,Y(0),b,Y(0),te,1.8)
 v+=T(a,14,su,te,12,'start',650)
 let eje=lado<2?'X':'Z'
 let pasos=Math.max(2,Math.floor((b-a)/80));pasos-=pasos%2
 for(let j=0;j<=pasos;j++){
  let t=j/pasos*long,v0=t-long/2;v+=L(X(t),base,X(t),base+5,pf,1)+T(X(t),base+20,fmt(v0,Math.abs(Math.round(v0)-v0)<.00001?0:2),pf,12,j===pasos?'end':j===0?'start':'middle')
 }
 v+=T(b,14,eje+' local · m',fg,12,'end',650)
 v+='<path d="'+q.map(e=>X(e[0])+','+Y(100*e[1])).map((p,i)=>(i?'L':'M')+p).join('')+'" fill="none" stroke="#75582d" stroke-width="2.25"/>'
 d.pasos.forEach((g,i)=>{
  if(g.lado!==lado)return
  let w0=X(g.pos+g.ancho/2)-X(g.pos-g.ancho/2),x=X(g.pos)
  v+=R(x-w0/2,top,w0,base-top,clr[i]+'23')+L(x-w0/2,top-3,x+w0/2,top-3,clr[i],4)
  if(x>a+90&&x<b-86)v+=T(x,18,'AB'[i],clr[i],13,'middle',700)
 })
 el.innerHTML=v+'<g id="cursor"></g>'
 $('borde').style.margin='0 '+(w-b-7)+'px 0 '+(a-7)+'px'
 leer=m=>{
  m=Math.min(long,Math.max(0,m));metros=m;entrada.value=m
  let y=interp(q,m),x=X(m),v=Y(y*100)
  $('cursor').innerHTML=L(x,top,x,base,fg,1.6,'stroke-dasharray="4,3"')+'<circle cx="'+x+'" cy="'+v+'" r="5.6" fill="'+fg+'" stroke="#fff" stroke-width="2"/>'
  let coord=lado<2?[m-long/2,y,(lado===0?-1:1)*d.fondo/2]:[(lado===2?-1:1)*d.ancho/2,y,m-long/2]
  let tell='X / Y / Z &nbsp; '+xx(coord,3)+' m'
  entrada.setAttribute('aria-valuetext',eje+' local '+fmt(m-long/2,3)+' metros. Terreno '+ncm(y))
  $('lectura').innerHTML='<b>Y &nbsp; '+ncm(y)+'</b><small>'+tell+'</small>'
 }
 entrada.max=long;entrada.step='0.001'
 el.onpointermove=e=>{if(e.pointerType==='mouse'||e.buttons===1)pos(e)}
 el.onpointerdown=pos
 function pos(e){const u=el.getBoundingClientRect();leer((w*(e.clientX-u.left)/u.width-a)*long/(b-a))}
 leer(metros)
}
function elegir(i){
 lado=i
 $('lados').querySelectorAll('button').forEach((el,j)=>el.setAttribute('aria-pressed',j===i))
 metros=d.pasos.find(g=>g.lado===i)?.pos??d.lados[i].perfil.at(-1)[0]/2
 planta();perfil()
}
function cargar(id){
 d=reg[id]||reg.GA01;datos.value=d.id
 let extra=['AL01','GR01'].includes(d.id),lote=d.fase==='En curso'?'En-curso/':'Solares/',p=lote+d.id+'/'
 $('fase').textContent=d.id+'   /   '+d.ciudad+'   ·   '+d.fase
 $('titulo').textContent=d.titulo
 $('mapa').href='Mapa.html#'+d.zona
 $('umbrales').href='Umbrales.html#'+d.id
 $('datos').textContent='Envolvente '+fmt(d.ancho)+' × '+fmt(d.fondo)+' m     ·     Resguardo '+fmt(d.resguardo)+' m     ·     Altura '+(extra?'máxima ':'propuesta ')+fmt(d.alto)+' m     ·     Giro '+fmt(d.giro,0)+'°'
 $('extremo').innerHTML='Terreno bajo la huella &nbsp; <b>'+ncm(d.bajo[2])+' a '+ncm(d.altoT[2])+'</b>.'
 $('uso').textContent=extra?(d.id==='AL01'?'Mantén 1,30 m de paso entre caballetes. Ajusta cada apoyo a su cota local.':'Mantén el paso de 3,20 m entre lados. El borde de la plataforma debe seguir el camino sin crear un escalón.'):'El suelo interior está en Y = 0. Prolonga el zócalo por debajo del punto más bajo. Reserva el espacio para salvar el desnivel dentro del edificio.'
 $('enlaces').innerHTML='<a href="'+p+'Encargo.md">Ficha ↗</a><a href="'+p+'Solar.obj" download>OBJ ↓</a><a href="'+p+'Solar.mtl" download>MTL ↓</a><a href="'+p+'Solar.json" download>Datos ↓</a>'
 $('nota').textContent='Mapa X / Y / Z    '+xx(d.origen,3)+' m. Relieve del mundo '+origen.mundo.slice(0,8)+'. Las cotas del perfil corresponden al terreno. Las franjas de color del OBJ están 8 mm por encima para que se distingan. La comprobación de accesos en juego queda para la integración de cada modelo.'
 $('lados').replaceChildren()
 d.lados.forEach((l,i)=>{let b=document.createElement('button');b.textContent=l.titulo;b.onclick=()=>elegir(i);$('lados').append(b)})
 d.pasos.forEach((g,i)=>{
  let e=$('puerta'+'AB'[i]),niv=g.centro[1],sig=niv<=0?'por debajo':'por encima'
  e.innerHTML='<strong>'+'AB'[i]+' · '+g.nombre+' &nbsp; / &nbsp; '+fmt(g.ancho)+' m</strong>Centro a '+ncm(Math.abs(niv))+' '+sig+' de Y = 0.<span>'+(extra?'Bordes':'Jambas')+' &nbsp; '+g.jambas.map(ncm).join(' y ')+'</span>'
  e.onclick=()=>elegir(g.lado)
 })
 elegir(d.pasos[0].lado)
}
entrada.oninput=()=>leer(+entrada.value)
entrada.onkeydown=e=>{if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){e.preventDefault();leer(metros+(['ArrowRight','ArrowUp'].includes(e.key)?1:-1)*(e.shiftKey ? .01 : .10))}}
datos.onchange=()=>{location.hash=datos.value}
addEventListener('hashchange',()=>cargar(location.hash.slice(1)))
addEventListener('resize',()=>perfil())
cargar(location.hash.slice(1))
</script></html>'''
if __name__=='__main__':publicar(*sys.argv[1:])
