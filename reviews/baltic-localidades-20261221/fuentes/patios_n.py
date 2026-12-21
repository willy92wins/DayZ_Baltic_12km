"""Patios secundarios y luz de referencia. Se respeta el carácter rural de los dominios menores."""
from enseres_n import *
from patios_z import rumbo
from atraque_n import colocar,eje_agua
def luz(c):
 if c.k not in MAYORES+VILLAS:return
 for i,(tag,w,g) in enumerate(c.ejes):
  if i>2 or w<1.6 or (c.k in VILLAS and i):continue
  if c.k in ('SE','PL','SK','VY','SV','BV','VS','NJ'):continue
  total=max(1,round(g.length/(38 if c.k in MAYORES else 58)))
  for j in range(total):
   t=(j+.37)*g.length/total
   p=np.array(g.interpolate(t).coords[0]);f=un(p-np.array(g.interpolate(max(.0,t-1.6)).coords[0]))
   izq=np.array([-f[1],f[0]])*(1 if i%2 else -1)
   n='lamp_ind'if c.k in ('SL','MG','NI','BA','LB','SH','KR')else 'lamp_city1'
   if j%5==1 and i==0:n='lamp_city2'
   if c.k in ('PE','PU','NA'):n='lamp_city3'
   for side in [izq,-izq]:
    if c.agregar('Luz · '+tag,p+side*(w+2.35),rumbo(side),[(n,0,0,0)],2.3):break
def limites(c):
 for j,d in enumerate(c.h):
  p=np.array(d['p']);a=d['a'];u,v=giro(a);w,l=np.array(CAT[d['n']]['bb'])*.5
  seq=int(d['ref'][-2:])+list(K).index(c.k)*3+5
  taller=d['uso']=='taller';villa=d['uso']=='casa';publico=d['uso']in ('tienda','servicio')
  if publico and d['n']=='cab':continue
  if villa:
   if c.k in ('NJ','VY','SE','SV') and seq%4==0:continue
   par=[('wood2_5','wood2_5_d',5.09),('woodvil_4','woodvil_4_2',4.1),('wood1d_5','wood1d_5_2',5.11),('vilvar2_4','vilvar2_4_d',4.11)]
  elif taller:par=[('tin_4','tin_4_2',4.13),('fen1_5','fen1_5',5.11)]
  elif c.k in ('PE','NA','PU','TO'):par=[('cbrk_5','cbrk_5_d',5.06),('cgrylow_5','cgrylow_5',5.09)]
  else:par=[('cbrk_5','cbrk_5_d',5.12),('cgrylow_5','cgrylow_5',5.08),('woodvil_4_2','woodvil_4',4.12)]
  n,m,sep=par[seq%len(par)]
  pol=sh.LineString(d['accesos'][0]['p'])
  pts=sh.get_coordinates(pol);fr=un(pts[1]-pts[0])
  top=round(abs(fr@u))
  # Alinear el cerco con la finca, evitando encerrar la entrada u ocupar la acera común.
  du,dv=(v,u)if top else(u,v);ax,az=(l,w)if top else(w,l)
  dv=dv*np.sign(dv@fr)
  hj=1 if seq%2 else -1
  pasos=[(p+hj*du*(ax+3.8)-dv*1.1,dv),(p-dv*(az+3.95),du),(p-hj*du*(ax+3.85)-dv*2.35,dv)]
  count=0
  for origin,dir in pasos:
   cierre=[('wall_'+n,-sep*.5,0,0),('wall_'+m,sep*.5,.007,0)]
   if c.agregar(d['ref']+' · linde',origin,rumbo(dir),cierre,1.96,(0,2.4)):
    count+=1
    if count==(2 if villa and seq%3 else 1):break
  if not count and seq%3:
   for origin,dir in pasos:
    if c.agregar(d['ref']+' · tapia',origin,rumbo(dir),[('wall_'+n,0,0,0)],1.35):break
  if d['uso']=='bloque'and c.k in ('PE','NA','PU','TO')and seq%3==0:
   c.agregar(d['ref']+' · piedra',p+dv*(-az-9.),rumbo(du),[('wall_stone',0,0,0)],3.)
def traseras(c):
 for d in c.h:
  p=np.array(d['p']);a=d['a'];u,v=giro(a);w,l=np.array(CAT[d['n']]['bb'])*.5
  sec=int(d['ref'][-2:])+list(K).index(c.k)*5+8
  kind=d['uso'];ref=d['ref']
  if d['n']=='cab':continue
  rng=np.random.default_rng(sec*71)
  b0,b1=np.array(d['salidas'][d['accesos'][0]['orden']]);fr=un(b1-b0)
  front=u if abs(fr@u)>.6 else v
  t=u if abs(fr@u)<.6 else v
  f=front*np.sign(front@fr);x=w if abs(t@u)>.6 else l;z=l if abs(t@u)>.6 else w
  h=1 if sec%2 else -1
  def apodar(lbl,pp,giro0,parts,radio,giros=(0,)):
   return c.agregar(ref+' · '+lbl,pp,giro0,parts,radio,giros)
  ss=p+t*h*(x*.5+1.)+f*(z+2.)
  if kind=='casa':
   if sec%4==0:apodar('correo',ss,rumbo(t),[('misc_postbox1',0,0,0)],2.)
   if sec%4==2:apodar('perro',ss,rumbo(t),[('misc_doghouse',0,0,23)],2.)
   # El fondo se abre al bosque. Variar pieza y lado según el acceso.
   nm=['misc_greenhouse','shed_w1','misc_chickencoop','misc_hutch','shed_w2','misc_greenhouse','shed_w3','shed_w4','misc_chickencoop'][sec%9]
   for px in (p-f*(z+7.)+h*t*(x*.69),p-t*h*(x+6.)-f*(z*.81)):
    if apodar('huerto',px,rumbo([-f[1],f[0]]),[(nm,0,0,0)],3.7,(0,8,-11)):break
   detalle=[('misc_woodpile1',0,0,0),('misc_woodblock',.94,.52,27)]if sec%3 else [('misc_woodreserve',0,0,0)]
   for side in (h,-h):
    if apodar('leña',p+side*t*(x+1.77)-f*1.4,rumbo(t),detalle,1.85):break
  elif kind=='taller':
   grupos=[[('misc_pallets1',0,0,0),('misc_pallet',-1.8,.13,7)],[('misc_boardspack1',0,0,0)],[('misc_tirepile',0,0,0),('misc_boxwooden',1.53,.1,12)],[('misc_pallets2',0,0,0)]]
   for lado in (h,-h):
    if apodar('trabajos',p+lado*t*(x+2.05)+f*1.6,rumbo(t)+6,grupos[sec%4],2.65):break
   if sec%3:apodar('trastienda',p-f*(z+5.25),a,[('shed_m3'if sec%2 else 'workshop_box',0,0,0)],3.4)
  else:
   if sec%3==1:
    apodar('banco',ss,rumbo([f[1],-f[0]]),[('misc_bench1',0,0,0)],1.6)
   if sec%3==0:
    apodar('patio',p-t*h*(x+4.6),a+5,[('misc_table_camp',0,0,0),('misc_bench3',.1,.94,-6)],2.6)
   if (sec%3==2 and c.k in MAYORES)or kind=='tienda':
    g=[('garbage_container',0,0,0),('garbage_container_paper'if sec%2 else 'garbage_container_glass',1.36,-.1,-4)]
    for lado in (h,-h):
     if apodar('recogida',p-t*lado*(x*.63)-f*(z+2.18),rumbo(t),g,2.2):break
def preparar_uno(datos):
 k,source,dest=datos
 c=Decorar(k,source)
 for d in c.h:
  for z in c.exc:
   assert z.distance(casco(d))>.32 and all(sh.LineString(g['p']).distance(z)>.85 for g in d['accesos']), (k,d['ref'],'equipo')
 sin=escenas(c)
 if k=='P26':c.det.append(colocar())
 n0=len(c.det)
 if k in K and k not in ALDEAS:
  luz(c);limites(c);traseras(c)
 if dest!='-':save(T/dest/(k+'.json'),c.det)
 f=T/'bocetos'/('detalle'+k+'.png')
 dibujo(k,550,180 if k=='TO'else 120 if k in K and k not in ALDEAS else 50,c,c.h+c.det).save(f)
 return f'{k} {len(c.h)} edificios {len(c.det)} objetos ({n0} escena)' + (' sin '+', '.join(sin)if sin else'')
def crear(source,dest,ks):
 paralelo(preparar_uno,[(k,source,dest)for k in ks])
 paneles(ks,'detalle','patios')
 if dest!='-' and set(ks)==set(BLOQUE):save(T/dest/'plano.json',dict(parcela=source,por_zona={k:len(read(T/dest/(k+'.json')))for k in BLOQUE}))
if __name__=='__main__':crear(sys.argv[1],sys.argv[2],bloques(sys.argv[3:]) if sys.argv[3:]else BLOQUE)
