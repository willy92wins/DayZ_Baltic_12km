"""Lectura independiente de ODOL, amplitud de las hojas y detección de contactos candidatos."""
from suelo_v import *
import itertools
from shapely import MultiPoint,STRtree,box as rect,Polygon
from collections import defaultdict
V=read(F/'versiones.json')
def raiz(k):return T/'piezas'/k/V[k]
def stage(k):return raiz(k)/'nativo/stage'/pref(k)
def registro(k):return read(raiz(k)/'edicion.json')
@functools.lru_cache(maxsize=100)
def modelo(path):return od.ODOL.from_bytes(path.read_bytes(),strict=True)
def modelo_k(k):
 p=stage(k)/(pref(k)+'.p3d')
 info=read(raiz(k)/'nativo.json')
 assert sha(p)==info['sha'] and sha(raiz(k)/'edicion.json')==info['modelo']
 from paridad_v import odol56
 lectura=read(raiz(k)/'paridad.json')
 assert lectura['odol']==info['sha'] and 'estandar' in lectura
 return odol56(p,True) if lectura['estandar'] else modelo(p)
def puntos(m,l):return A([vec(x)for x in l.vertices])+vec(m.model_info.bounding_center)
def prox(pr):
 m=pr.model.lstrip(chr(92)).replace(chr(92),'/').lower().removesuffix('.p3d')+'.p3d'
 assert m.startswith('dz/') and '..'not in m
 return m,vec(pr.transformation.position),A([vec(q)for q in pr.transformation.orientation.columns])
def hijos(l):
 for i,pr in enumerate(l.proxies):
  path,pos,R=prox(pr)
  yield Path(path).stem+'#'+str(i),modelo(DZ/path),pos,R
def gj(k):
 ed=registro(k);m=modelo_k(k);l=next(l for l in m.lods if kind(l)==GEOM)
 v=engine(puntos(m,l))
 sel={s.name:s for s in l.named_selections}
 piezas=[(s.name,s.selected_vertices,v[s.selected_vertices])for s in l.named_selections if s.name.startswith('component')]
 assert piezas and all(len(a[1])>=4 for a in piezas)
 doors={};locked=set();extra=[]
 for j,(an,ax)in enumerate(zip(m.animations.classes,m.animations.axis_data[m.lods.index(l)])) if ed['puertas']else ():
  name=an.anim_source.lower()
  selP=sel[name].selected_vertices
  components=[a for a in piezas if set(a[1]).intersection(selP)]
  assert len(components)==1 and set(components[0][1])==set(selP)
  locked.add(components[0][0])
  doors[name]=dict(v=v[selP],an=an,ax=tuple(vec(q)for q in ax))
 for a,ids,p in piezas:
  if a not in locked:extra.append((a,p))
 for name,obj,pos,R in hijos(m.lods[0]):
  l2=next((l for l in obj.lods if kind(l)==GEOM and l.faces),None)
  if l2:
   v=engine(puntos(obj,l2)@R+pos)
   parts=[s for s in l2.named_selections if s.name.startswith('component') and s.selected_vertices]
   if parts:extra.extend((name,v[s.selected_vertices])for s in parts)
   else:extra.append((name,v))
  else:
   v=engine(puntos(obj,obj.lods[0])@R+pos)
   extra.append(('visual_'+name,v))
 return doors,extra
def transform(v,an,ax,phase):
 a,b=ax;x=engine(v)
 if an.anim_type==0:
  assert b[1]>.99 and abs(an.angle0)<1e-6
  return engine((x-a)@rot(math.degrees(an.angle1)*phase)+a)
 assert an.anim_type==4 and not an.offset0
 return engine(x+b*an.offset1*phase)
def solve(k):
 ed=registro(k);doors,st=gj(k)
 pts={};areas={};q=[]
 for i,(name,v)in enumerate(st):
  if len(v)<4:continue
  shape=MultiPoint(v[:,:2]).convex_hull
  if shape.area<1e-8:continue
  q.append([name,shape,*bounds(v)[:,2],bounds(v)])
 ids=STRtree([r[1]for r in q])
 def contactos(n,p,z,Z):
  for j in ids.query(p):
   m,r,t,T,bb=q[j]
   if m==n:continue
   if ('#'not in n and '#'not in m)and n.startswith('component'):continue
   h=min(Z,T)-max(z,t)
   if h<.004:continue
   a=r.intersection(p)
   if a.area<.00003:continue
   yield m,h,a.area,bb
 choques=defaultdict(list)
 for n,p,z,Z,bb in q:
  if '#'not in n:continue
  for m,h,area,bb1 in contactos(n,p,z,Z):
   if '#'in m and m<n:continue
   choques[(n,m)].append((h,area,bb,bb1))
 clashes=[]
 for (n,m),ls in choques.items():
  h,a,v,v1=max(ls,key=lambda v:v[1]*v[0])
  clashes.append(dict(a=n,b=m,alto=h,area=a,caja=v,otra=v1))
 perfiles=defaultdict(list);barridos=[]
 for data in ed['puertas']:
  name=data['bone'];paso=data['paso']
  puerta=doors[name];v=puerta['v'];ini=transform(**puerta,phase=0);fin=transform(**puerta,phase=1)
  eje=0 if data['axis']=='x'else 1
  assert abs(float(np.ptp(v[:,eje]))-data['ancho'])<.001 and abs(float(np.ptp(v[:,2]))-data['alto'])<.001
  perfiles[paso].append((data,bounds(ini)[:,eje],bounds(fin)[:,eje]))
  cruces=defaultdict(list)
  for angle in range(0,101,2):
   p=transform(**puerta,phase=angle/100)
   poly=MultiPoint(p[:,:2]).convex_hull
   for m,h,a,bb in contactos(name,poly,*bounds(p)[:,2]):cruces[m].append((angle,h,a,bb))
  for m,ls in cruces.items():
   e,h,a,b=max(ls,key=lambda v:v[2]*v[1])
   barridos.append(dict(puerta=paso,id=name,obj=m,fase=e,desde=ls[0][0],hasta=ls[-1][0],alto=h,area=a,bb=b))
 luces=[]
 for paso,profs in perfiles.items():
  it=profs[0][0];l,r=it['lo'],it['hi']
  cierre=sum(max(0,min(r,v[1])-max(l,v[0]))for _,v,_ in profs)
  apertura=(r-l)-sum(max(0,min(r,v[1])-max(l,v[0]))for _,_,v in profs)
  assert (r-l)-cierre<.099 and apertura>.876,(k,paso,cierre,apertura)
  luces.append(dict(paso=paso,hueco=r-l,cubierto=cierre,libre=apertura,altura=it['altura'],fase0=[v for _,v,_ in profs],fase1=[v for _,_,v in profs]))
 det=dict(fichero=V[k],odol=read(raiz(k)/'nativo.json')['sha'],puertas=luces,candidatos=clashes,barridos=barridos)
 save(RES/(k+'-contactos.json'),det)
 print(k,'muebles',len(ed['proxies']),'puertas',len(doors),'candidatos',len(clashes),'barridos',len(barridos),flush=True)
 return det
if __name__=='__main__':
 for k in (sys.argv[1:]or KS):solve(k)
