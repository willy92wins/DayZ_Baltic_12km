"""Lindes parciales, patios de servicio, huertos y alumbrado en los puntos de decisión."""
from escenas_z import *
def rumbo(e):return float(np.rad2deg(np.arctan2(-e[1],e[0])))
def luz(c):
 dx={'G':[26,42,38,38],'L':[37,28,33,39],'N':[26,30,39,35]}[c.k]
 for i,(tag,w,g) in enumerate(c.ejes):
  if i>3 or w<1.6:continue
  total=round(g.length/dx[i])
  for j in range(total):
   t=(j+.37)*g.length/total
   p=np.array(g.interpolate(t).coords[0]);f=un(p-np.array(g.interpolate(max(.0,t-1.6)).coords[0]))
   izq=np.array([-f[1],f[0]])*(1 if i%2 else -1)
   if i==0 and c.k=='L'and j<1:continue
   n='lamp_ind'if c.k=='L'and i in (0,2) and j%2==0 else 'lamp_city1'
   if j%5==1 and i==0:n='lamp_city2'
   for side in [izq,-izq]:
    if c.agregar('Luz · '+tag,p+side*(w+2.35),rumbo(side),[(n,0,0,0)],2.3):break
 for j,(x,z) in enumerate({'G':[(-18,24),(-4,30),(6,2),(-27,-22)],'L':[(-63,55),(-45,64),(-36,38),(-8,89)],'N':[(-100,30),(-121,44),(-88,71),(-42,29)]}[c.k]):
  c.agregar('Plaza · alumbrado',c.o+[x,z],96+j*52,[('lamp_city1'if j%2 else 'lamp_city2',0,0,0)],2.6)
def limites(c):
 for j,d in enumerate(c.h):
  p=np.array(d['p']);a=d['a'];u,v=giro(a);w,l=np.array(CAT[d['n']]['bb'])*.5
  seq=int(d['ref'][-2:])+{'G':3,'L':6,'N':2}[c.k]
  taller=d['uso']=='taller';villa=d['uso']=='casa';publico=d['uso']in ('tienda','servicio')
  if publico and d['n']=='cab':continue
  if villa:
   par=[('wood2_5','wood2_5_d',5.09),('woodvil_4','woodvil_4_2',4.1),('wood1d_5','wood1d_5_2',5.11),('vilvar2_4','vilvar2_4_d',4.11)]
  elif taller:par=[('tin_4','tin_4_2',4.13),('fen1_5','fen1_5',5.11)]
  elif c.k=='N':par=[('cbrk_5','cbrk_5_d',5.06),('cgrylow_5','cgrylow_5',5.09)]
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
  if d['uso']=='bloque'and c.k=='N'and seq%3==0:
   c.agregar(d['ref']+' · piedra',p+dv*(-az-9.),rumbo(du),[('wall_stone',0,0,0)],3.)
def traseras(c):
 for d in c.h:
  p=np.array(d['p']);a=d['a'];u,v=giro(a);w,l=np.array(CAT[d['n']]['bb'])*.5
  sec=int(d['ref'][-2:])+{'G':1,'L':8,'N':2}[c.k]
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
   if sec%3==2 or kind=='tienda':
    g=[('garbage_container',0,0,0),('garbage_container_paper'if sec%2 else 'garbage_container_glass',1.36,-.1,-4)]
    for lado in (h,-h):
     if apodar('recogida',p-t*lado*(x*.63)-f*(z+2.18),rumbo(t),g,2.2):break
def preparar_patios(source,dest,ks):
 grupos={}
 for k in ks:
  c=Decorar(k,source);escenas(c);luz(c);limites(c);traseras(c)
  d=c.det;print(k,len(d),collections.Counter(x['clase_urbana']for x in d),flush=True)
  grupos[k]=d
  save(T/dest/(k+'.json'),d)
 if set(ks)==set(K):save(T/dest/'plano.json',dict(parcela=source,por_zona={k:len(u)for k,u in grupos.items()}))
if __name__=='__main__':preparar_patios(*sys.argv[1:3],sys.argv[3]if len(sys.argv)>3 else K)
