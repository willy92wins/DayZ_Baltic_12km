from trazas import *
def eje_local(q,u,v,a=0):
 return (*q.rel(u,v),q.a+a)
def agrupar(ls,prioridad):
 return sorted(ls,key=lambda o:prioridad.index(o.uso)if o.uso in prioridad else 99)
def solido(o):
 if o.k.startswith(('lamp_','power_pole')):return o.solido
 return o.huella
@lru_cache(4)
def barreras(loc):
 mm=masks()
 ix,ll=nodes(sh.box(*V[loc]).buffer(50).bounds)
 b=(mm['hum']|mm['situacion_agua']|mm['situacion_apoyos']|mm['litoral_wet']|mm['zonasv_agua'])[ix]
 u=ll[b]
 wet=sh.union_all(sh.box(u[:,0]-3.,u[:,1]-3.,u[:,0]+3.,u[:,1]+3.))
 vias=sh.union_all([g for _,g in reservas_vias(loc)])
 sh.prepare(wet);sh.prepare(vias)
 return wet,vias
def celdas(geom,s=12,esp=0):
 x,z,X,Z=geom.bounds
 for i in range(math.floor((x-esp)/s),1+math.floor((X+esp)/s)):
  for j in range(math.floor((z-esp)/s),1+math.floor((Z+esp)/s)):yield i,j
class Orden:
 def __init__(self):
  self.d={};self.g=defaultdict(list);self.omitidas=[];self.n=Counter()
  for q in edificios():self.insertar(q)
 def lista(self):return list(self.d.values())
 def __getitem__(self,ref):return self.d[ref]
 def vecinos(self,q,esp=3.):
  visto=set()
  for celda in celdas(q.huella,esp=esp):
   for j in self.g[celda]:
    if j in visto:continue
    visto.add(j);yield self.d[j]
 def insertar(self,o):
  assert o.ref not in self.d
  self.d[o.ref]=o
  for c in celdas(o.huella):self.g[c].append(o.ref)
  return o
 def rechazo(self,o,mar=.18,aire=.22):
  g=solido(o)
  a,b=barreras(o.loc)
  if sh.intersects(a,g):return 'borde'
  if sh.dwithin(b,g,mar):return 'paso'
  y=suelo(sh.get_coordinates(g))
  if y.min()<1.45:return 'orilla'
  if o.uso=='verde':
   if sh.dwithin(a,g,.4):return 'ribera'
  if not o.permanente and np.ptp(y)>max(.47,.27*max(o.w,o.l)):return 'desnivel'
  for v in self.vecinos(o,11 if o.uso=='verde'else 6):
   d=g.distance(solido(v))
   if v.futuro and d<max(2.6,o.radio+1.6):return v.ref
   if 'verde'in (o.uso,v.uso):
    if o.uso==v.uso:dis=(o.radio+v.radio)*.43
    else:
     f,t=(o,v) if v.uso=='verde'else (v,o)
     dis=t.radio*(.85 if f.permanente else .12 if f.uso=='cerca' else .33)
     if d<dis and f.k.startswith('lamp_'):return f.ref
    if d<dis:return v.ref
   if v.uso==o.uso=='cerca'and o.serie==v.serie:continue
   if v.uso==o.uso=='calle'and o.serie==v.serie:continue
   if 'calle'in (o.uso,v.uso):
    if d<.015:return v.ref
    continue
   if o.permanente and v.permanente and d<1.46:return v.ref
   if o.uso==v.uso=='cerca'and o.serie!=v.serie and d<.55:return v.ref
   if d<aire:return v.ref
   if d<=6 and (any(w.intersects(g)for w in v.pasillos)or any(w.intersects(solido(v))for w in o.pasillos)):return v.ref+' acceso'
  return ''
 def opciones(self,ref,k,cand,uso='detalle',serie='',modo='',esc=1.,nivel=0,mar=.18,aire=.22,avisa=True):
  if not modo:modo='pie'if k.startswith(('lamp_','power_pole'))else 'origen'if uso=='verde'else 'caja'
  porque=Counter()
  for x,z,a in cand:
   o=Pieza(ref,k,x,z,a,uso,serie or ref,modo,esc,nivel)
   motivo=self.rechazo(o,mar,aire)
   if not motivo:return self.insertar(o)
   porque[motivo]+=1
  if avisa:self.omitidas.append((ref,k,dict(porque.most_common(3))))
 def colocar(self,ref,k,x,z,a,uso='detalle',radio=0,paso=.55,**kw):
  def variantes():
   yield x,z,a
   if radio:
    for s in np.linspace(paso,radio,max(1,int(round(radio/paso)))):
     for w in [0,180,90,270,45,225,135,315]:
      xx,zz=marco([x,z],a+w,s,0)
      yield xx,zz,a
  return self.opciones(ref,k,variantes(),uso,**kw)
 def marca(self,ref,k,x,z,a=0,r=1.6,**kw):
  return self.colocar(ref,'misc_'+k,x,z,a,radio=r,**kw)
def reporte(om):
 print(Counter((o.loc,o.uso)for o in om.lista()))
 if om.omitidas: print('pendientes',len(om.omitidas),*om.omitidas[:36],sep='\n')
