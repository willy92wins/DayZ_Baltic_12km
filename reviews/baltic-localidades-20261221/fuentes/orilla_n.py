"""Comparación interactiva de planta y secciones con medidas del WRP y las caras visibles del PBO."""
from cauce_n import *
from ribera_n import orilla
from curso_n import capturar
def linea(t):
 return [[round(float(x),3),round(float(z),3)] for x,z in t]
def recoger(caja):
 t=T/caja;ri=read(t/'rio.json')
 h=zona_alturas(read(t/'seleccion.json'));w=read(t/'wrp.json')
 assert w['wrp']==ri['mundo']and code(h.tobytes())==ri['alturas']
 res={}
 with np.load(t/'cotas-hidricas.npz',allow_pickle=False)as f:
  assert str(f['wrp'])==ri['mundo']
  for name in ('recodo','huerta'):
   antes=capas_locales(name,False)
   actual=capturar(f,name,['placa','rio','grava'])
   x,z,u,v=FRENTE[name];cas=ri['control'][name]
   base={'marco':[x,z,u,v],'agua':{},'perfil':[],'curvas':[]}
   for stamp in ('antes','vista','contacto'):
    formas=sh.get_parts(sh.from_wkt(cas[stamp]['superficie']))
    base['agua'][stamp]=[[linea(p.exterior.coords)]+[linea(s.coords)for s in p.interiors]for p in formas]
   for nh in [H,h]:
    X=np.linspace(x,u,1+int((u-x)*5));Z=np.linspace(z,v,1+int((v-z)*5))
    q=np.stack(np.meshgrid(X,Z),-1)
    y=cota(nh,q)
    base['curvas'].append([[linea(o.exterior.simplify(.105).coords)for o in sh.get_parts(profundidad_a_contorno(X,Z,y-c))if o.area>1.]for c in np.arange(4.,8.26,.5)])
   pts=[(7941+j*6,6801+j*6)for j in range(5)] if name=='recodo'else[(7851,6705),(7853,6706),(7848,6703)]
   ang=np.array([-1.,1.])/np.sqrt(2.)if name=='recodo'else np.array([-.422618,.906308])
   for pos in pts:
    eje=np.linspace(-13.,13.,261)if name=='recodo'else np.linspace(-8.,8.,161)
    q=np.array(pos)[None,:]+ang[None,:]*eje[:,None]
    col=dict(x=pos[0],z=pos[1],extremos=linea(q[[0,-1]]),ancho=float(eje[-1]-eje[0]))
    for stamp,m,nh in [('antes',antes,H),('vista',actual,h)]:
     a,g,agua=orilla(q,m,nh);y=np.maximum(a,g);ag=agua-y
     col[stamp]=np.round(y,3).tolist()
     col[stamp+'W']=np.round(np.maximum(y,agua),3).tolist()
     col[stamp+'h']=round(float(ag[len(y)//2]),3)
    base['perfil'].append(col)
   res[name]=base
 return ri['mundo'],res
def dibujar(caja,web):
 wrp,geo=recoger(caja)
 f=OUT if web=='publico'else T/web
 body=HTML.replace('SUSTITUIR_DATOS',json.dumps(geo,ensure_ascii=False,separators=(',',':'))).replace('EL_MUNDO',wrp[:8])
 path=outdata(f/'Orilla.html',body.encode('utf8'))
 print(wrp,sha(path),path.stat().st_size)
 print({k:[(t['antesh'],t['vistah'])for t in q['perfil']]for k,q in geo.items()})
HTML='''<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Orédezh · Cuaderno de campo de Baltic</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f3ea;color:#19352e;font:16px/1.48 system-ui,sans-serif}
header{background:#173932;color:#faf8e9}header>div,main{max-width:1270px;margin:auto;padding:21px 36px}
header>div,.fila{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
a{color:inherit;text-underline-offset:4px}small,.mon{font-size:12px;letter-spacing:1.55px;font-weight:700;text-transform:uppercase}
h1{font:500 clamp(31px,4vw,48px)/1.07 Georgia,serif;letter-spacing:-.7px;margin:9px 0 15px}
p{margin:7px 0 15px}p.intro{max-width:810px;color:#405950}button{padding:10px 15px;border:1px solid #b0bfae;border-radius:4px;color:#19352e;background:transparent;font:600 14px/1.25 system-ui;cursor:pointer}
button[aria-pressed=true]{background:#1b5043;color:#fff;border-color:#1b5043}button:hover{border-color:#163d34;box-shadow:0 0 0 1px #163d34}
button:focus-visible,a:focus-visible{outline:3px solid #da692c;outline-offset:3px}nav{display:flex;gap:6px;flex-wrap:wrap}main>nav{margin:9px 0 19px}
#vista{display:grid;grid-template-columns:1fr 1fr;gap:18px;background:none}section{border:1px solid #c8d1c2;border-radius:6px;background:#fffef9;overflow:hidden}
.banda{display:flex;align-items:baseline;justify-content:space-between;gap:6px;padding:12px 17px}h2{font-size:20px;letter-spacing:-.3px;line-height:1.2;margin:0}
.dato{font-size:13px;font-weight:650;color:#456355}.antes .dato{color:#a34825}svg{display:block;width:100%;height:auto}.plano{background:#e5e8d7;max-height:51vh}
.ley{display:flex;flex-wrap:wrap;gap:6px 21px;align-items:center;margin:15px 0 21px;font-size:13px;color:#3e554b}
.ley b:before{content:"";display:inline-block;width:17px;height:10px;background:#448fa7;margin-right:8px}.ley .ant:before{background:#e2af77}.ley .ve:before{background:#bfd1ad}.ley .sec:before{background:#913613;height:3px;vertical-align:3px}
#seccion{padding:20px 24px}#traza{max-width:1030px;margin:auto}.sub{color:#425b51;font-size:14px}
#texto{padding:10px 14px;border-left:3px solid #bb632d;background:#f6f1e4;font-size:15px}
footer{padding:20px 0 12px;color:#4d6358;font-size:13px}
@media(max-width:730px){main,header>div{padding:15px 13px}.fila{gap:9px}#vista{gap:8px}.banda{padding:9px 7px;display:block}h2{font-size:17px}.dato{font-size:12px}#seccion{padding:15px 11px}button{padding:9px 13px}small{font-size:10px}.intro{font-size:14px}.ley{font-size:12px;gap:6px 12px}#texto{font-size:14px}}
@media(max-width:580px){#vista{grid-template-columns:1fr}#vista .banda{display:flex}}
</style>
<header><div><small>Baltic &nbsp; / &nbsp; L2648 &nbsp; · &nbsp; Síverski</small><a href="Mapa.html#L2648">Volver al mapa ↗</a></div></header>
<main><div class="fila"><h1>El Orédezh junto al pueblo</h1><span class="mon">Geometría &nbsp; · &nbsp; EL_MUNDO</span></div>
<p class="intro">Cinco crestas de tierra dividían el recodo. Un sexto corte aparecía junto a la huerta. Compara los dos terrenos y elige una sección para ver dónde asomaba el fondo.</p>
<nav id="tabs" aria-label="Zona del río"><button id="a">El recodo</button><button id="b">La huerta</button></nav>
<div id="vista">
<section class="antes"><div class="banda"><h2>Antes</h2><span class="dato" id="partes"></span></div><svg id="izq" class="plano" role="img" aria-label="Planta antes del ajuste"></svg></section>
<section><div class="banda"><h2>Ahora</h2><span class="dato">Cauce continuo</span></div><svg id="der" class="plano" role="img" aria-label="Planta tras el ajuste"></svg></section>
</div>
<div class="ley"><b>Agua</b><b class="ant">Tierra ahora sumergida</b><b class="ve">Relieve</b><b class="sec">Sección elegida</b></div>
<section id="seccion"><div class="fila"><h2 id="titulo"></h2><nav id="indices" aria-label="Seleccionar sección"></nav></div>
<p class="sub">Elige un número del plano o de la fila. El corte parte de la margen noroeste. La línea discontinua muestra el perfil anterior.</p>
<svg id="traza" role="img" aria-label="Sección transversal en metros"></svg><div id="texto" aria-live="polite"></div></section>
<footer>La planta usa la misma escala a ambos lados. Las curvas de nivel se separan 50 cm. La sección amplía la altura para distinguir centímetros. Las cotas incorporan terreno y grava visible. El nivel del agua se conserva en 3,975 m. Los dibujos se calculan con el relieve y los modelos del mapa. Las fotos del cliente se identifican aparte.</footer>
</main><script>
const geo=SUSTITUIR_DATOS, by=id=>document.getElementById(id), num=t=>t.toLocaleString('es-ES',{maximumFractionDigits:2}), path=(linea,xy)=>'M'+linea.map(a=>xy(a).join(',')).join('L')
let key='recodo', elegida=0
function planta(id,d,before){
 const [x0,z0,x1,z1]=d.marco,k=590/(x1-x0),h=(z1-z0)*k,el=by(id)
 el.setAttribute('viewBox','0 0 590 '+h)
 const xy=([x,z])=>[+(k*(x-x0)).toFixed(2),+(k*(z1-z)).toFixed(2)]
 const cerrado=g=>g.map(poly=>poly.map(line=>path(line,xy)+'Z').join('')).join('')
 let s=''
 d.curvas[before?0:1].forEach((sub,i)=>{
  for(let t of sub)s+='<path d="'+path(t,xy)+'Z" fill="#699d5c" fill-opacity=".09" stroke="#71936d" stroke-width=".79" stroke-opacity=".62"/>'
 })
 if(before)s+='<path fill-rule="evenodd" d="'+cerrado(d.agua.vista)+'" fill="#e2af77"/>'
 let v=before?d.agua.antes:d.agua.vista
 s+='<path fill-rule="evenodd" d="'+cerrado(v)+'" fill="#4994a7" stroke="#296678" stroke-width="1.2"/>'
 d.perfil.forEach((v,i)=>{
  const mark=elegida===i,[a,b]=v.extremos.map(xy)
  if(mark)s+='<path d="M'+a+'L'+b+'" fill="none" stroke="#fff9dc" stroke-width="5"/><path d="M'+a+'L'+b+'" fill="none" stroke="#913613" stroke-width="2.6"/>'
  let co=b.slice();co[0]+=key==='huerta'?(i===1?10:i===2?-10:0):0;
  let cc=mark?'#913613':'#304a40'
  s+='<g data-corte="'+i+'" style="cursor:pointer"><title>Ver sección '+(i+1)+'</title><circle cx="'+co[0]+'" cy="'+co[1]+'" r="'+(mark?17:14)+'" fill="'+cc+'" stroke="#fffafa" stroke-width="1.85"/><text x="'+co[0]+'" y="'+(co[1]+6)+'" font-size="17" font-weight="700" fill="#fff" text-anchor="middle">'+(i+1)+'</text></g>'
 })
 let l=key==='recodo'?10:5
 s+='<g fill="#18372e" font-size="14" font-weight="650"><rect x="14" y="'+(h-50)+'" width="'+(l*k+24)+'" height="38" rx="4" fill="#fffff4" opacity=".91"/><path d="M26 '+(h-26)+'h'+l*k+'" stroke="#18372e" stroke-width="3"/><text x="26" y="'+(h-32)+'">'+l+' m</text><text x="558" y="33" text-anchor="middle">N</text><path d="M558 40 l-7 21 7-5 7 5 Z"/></g>'
 el.innerHTML=s
 el.querySelectorAll('[data-corte]').forEach(g=>g.onclick=()=>{elegida=+g.dataset.corte;iniciar()})
}
function seccion(t){
 const el=by('traza'),w=el.getBoundingClientRect().width,an=Math.max(300,Math.round(w))
 const vmin=Math.floor(2*Math.min(...t.vista,...t.antes))*.5-.25,vmax=Math.ceil(2*Math.max(...t.antes,...t.vista))*.5+.2
 const piso=187,left=43,right=an-12,y=v=>+(piso-169*(v-vmin)/(vmax-vmin)).toFixed(2)
 const x=u=>+(left+(right-left)*u).toFixed(2)
 const puntos=a=>a.map((v,i)=>[x(1-i/(a.length-1)),y(v)])
 const linea=a=>'M'+puntos(a).join('L')
 const relleno=a=>linea(a)+'L'+left+','+piso+'L'+right+','+piso+'Z'
 el.setAttribute('viewBox','0 0 '+an+' 216')
 let s='<path d="'+relleno(t.vistaW)+'" fill="#80bacc"/><path d="'+relleno(t.vista)+'" fill="#cad7b3"/>'
 for(let i=Math.ceil(vmin);i<=vmax;i++){
  s+='<path d="M'+left+' '+y(i)+'H'+right+'" stroke="#516448" opacity=".28"/><text x="'+(left-6)+'" y="'+(y(i)+4)+'" fill="#364939" font-size="12" text-anchor="end">'+i+' m</text>'
 }
 s+='<path d="'+linea(t.antes)+'" fill="none" stroke="#ac572d" stroke-width="2.4" stroke-dasharray="6 5"/><path d="'+linea(t.vista)+'" fill="none" stroke="#1b4e43" stroke-width="2.5"/><path d="M'+x(.5)+' 13V'+piso+'" stroke="#913613" stroke-dasharray="3 5"/>'
 for(let a of [0,.5,1])s+='<text x="'+x(a)+'" y="204" font-size="12" fill="#43594d" text-anchor="'+(a==0?'start':a==1?'end':'middle')+'">'+num(t.ancho*(a-.5))+' m</text>'
 el.innerHTML=s
 const frase=n=>Math.abs(n)<.005?'el terreno toca la lámina':n>0?'hay '+num(n*100)+' cm de agua':'el terreno sobresale '+num(-n*100)+' cm'
 const ayer=n=>Math.abs(n)<.005?'el terreno tocaba la lámina':n>0?'había '+num(n*100)+' cm de agua':'el terreno sobresalía '+num(-n*100)+' cm'
 by('texto').textContent='En el centro de la sección '+ayer(t.antesh)+' y ahora '+frase(t.vistah)+'.'
}
function iniciar(){
 let d=geo[key]
 by('a').setAttribute('aria-pressed',String(key==='recodo'))
 by('b').setAttribute('aria-pressed',String(key==='huerta'))
 by('partes').textContent=key==='recodo'?'6 pozas':'2 tramos'
 by('indices').replaceChildren()
 d.perfil.forEach((t,i)=>{
  let b=document.createElement('button')
  b.textContent=i+1
  b.setAttribute('aria-label','Sección '+(i+1));b.setAttribute('aria-pressed',String(elegida===i))
  b.onclick=()=>{elegida=i;iniciar();by('indices').children[i].focus({preventScroll:true})}
  by('indices').append(b)
 })
 const t=d.perfil[elegida]
 by('titulo').textContent='Sección '+(elegida+1)+' · X '+t.x+' / Z '+t.z
 planta('izq',d,true);planta('der',d,false);seccion(t)
}
by('a').onclick=()=>{key='recodo';elegida=0;iniciar()}
by('b').onclick=()=>{key='huerta';elegida=0;iniciar()}
iniciar()
addEventListener('resize',()=>seccion(geo[key].perfil[elegida]))
</script></html>'''
if __name__=='__main__':dibujar(*sys.argv[1:])
