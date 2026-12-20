"""Relación entre la fachada y la calle. Cada escena deja una banda de circulación libre."""
from patios_b import *
def grupo(d,code,seed,bordes,locales,plantas,radio):
 opciones=[]
 for xz,a,side,k in postura(d,code,seed):
  if dist(xz-ORIGEN[d['k']])>133.:continue
  gs=[];items=[]
  for key,x,z,ang in modelos(code.upper(),seed):
   p=xz+np.array([side*x,z])@giro(a)
   r=calcular_obj(key,p,ang+a)
   if r is None:break
   g,datum=r
   if len(gs)and min(g.distance(v)for v in gs)<.029:break
   if len(bordes.query(g,predicate='intersects')):break
   if len(locales)and min(sh.distance(locales,g))<1.38:break
   gs.append(g);items.append(datum)
  else:
   v=sh.union_all(gs);n=int((sh.distance(plantas,v)<radio).sum())
   coste=n*2.+k*.039+(side!=int(1 if code.isupper()else -1))*.72
   opciones.append((coste,gs,items))
   if coste==0:break
 if not opciones:return [],[]
 _,gs,items=min(opciones,key=lambda a:a[0])
 return gs,items
def amueblar(k,casas):
 s=Solar(k)
 edificios,pasillos=cuerpos(casas)
 sitios=[edificios.buffer(.91),pasillos.buffer(1.81)]
 sitios.extend(g.buffer(1.19 if t=='verde'else 2.8)for t,g in s.fijos.values())
 sitios.extend(g.buffer(RETIRO[t]+.9)for t,g in s.vias)
 sitios.extend(celdas(s))
 if k in HITOS:sitios.append(sh.Point(HITOS[k]).buffer(14))
 bordes=sh.STRtree(sitios);locales=[];escenas=[];omitidas=[]
 plantas=sh.points(s.xz);r=np.maximum(s.rad[:,0],s.rad[:,1]*.85)
 for j,(d,codigos)in enumerate(zip(casas,PATIOS[k[1:]].split(),strict=True)):
  if codigos=='-':continue
  for i,code in enumerate(codigos):
   seed=70427+int(k[1:])*991+j*9173+i*1285
   gs,items=grupo(d,code,seed,bordes,locales,plantas,r)
   if not items:omitidas.append((d['ref'],code))
   for l,it in enumerate(items):
    it.update(k=k,ref=d['ref']+'-'+str(i)+chr(97+l),casa=d['ref'],motivo=code)
   locales.extend(gs);escenas.extend(items)
 return escenas,omitidas
@lru_cache(None)
def huellas(n):
 f=forma(n)
 return np.vstack([f.v[x]for x in ('V','G')])-f.c
def exterior(d):
 m=np.asarray(d['matrix']);p=huellas(d['path'])@m[:9].reshape(3,3)+m[9:]
 return sh.convex_hull(sh.multipoints(p[:,::2])).simplify(.01)
def ejecutar(lotes,dest):
 grupos=read(T/lotes/'viviendas.json');piezas={};faltas=[]
 for k,casas in grupos.items():
  piezas[k],faltan=amueblar(k,casas);faltas.extend(faltan)
 p=[r for g in piezas.values()for r in g]
 print(len(grupos),len(p),'variantes',collections.Counter(d['uso']for d in p),flush=True)
 print('Patios sin espacio suficiente para algún detalle',len(faltas),faltas[:14])
 save(T/dest/'jardines.json',dict(lotes=lotes,piezas=piezas,omitidas=faltas))
if __name__=='__main__':ejecutar(*sys.argv[1:])
