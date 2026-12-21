"""Frentes elegidos a mano. Ajuste local de cada tipología sobre la cara real del terreno."""
from trama_n import *
from parcelas_z import CAT,uso,paso,casco,proponer,exterior,trans,intgr,Barrio as BaseParcelas
from salidas_z import Red as BaseRed,dotline,recortar
import heapq
from lectura_n import dibujo
from frentes_n import MESAS
from puestos_n import EXTRA
import os,contextlib
from concurrent.futures import ProcessPoolExecutor
PREFERIR={
 't1':'W','t2':'E','t3':'E','t4':'E','p1':'W','p2':'S','p3':'S','p4':'N','w2':'W',
 'v4':'E','v9':'E','cab':'N','g3':'N'}
CODIGO={'S':0,'E':90,'W':-90,'N':180}
CAT.update(read(T/'datos/postes02.json'))
PREFERIR.update({n:t[2][0][1] for n,t in EXTRA.items()})
def cerca_via(p,g):
 # Promediar la tangente sin girar en abanico las casas de fondo de calle.
 pt=sh.Point(p);t=g.project(pt)
 a,b=[np.array(g.interpolate(max(0,min(g.length,t+h))).coords[0])for h in (-5.2,5.2)]
 n=un((b-a)[::-1]*[1,-1]);f=np.array(g.interpolate(t).coords[0])-p
 if np.dot(f,n)<0:n=-n
 if np.dot(f,n)<.6*norm(f):n=un(f)
 return float(np.degrees(np.arctan2(-n[0],-n[1])))
class Barrio(Ciudad):
 actualizar=BaseParcelas.actualizar
 def __init__(self,k):
  super().__init__(k);self.l=[]
  self.base=obstaculos(self.s)+[self.solar.buffer(1.7)]+[g.buffer(1.12)for g in self.plazas]+[g.buffer(1.42)for g in self.franjas]
  self.peat=[g for j,(t,g)in self.s.fijos.items()if t!='calzada']+[self.solar]+list(celdas(self.s))
  self.ob=sh.STRtree(self.base);self.actualizar()
 def poner(self,i,cadena,x,z,a=None,radio=7.6):
  p=self.o+[x,z];ref=self.k+'-E%02d'%i
  if a==None:a=cerca_via(p,min(self.validas,key=sh.Point(p).distance))
  for propuesta in cadena.split('/'):
   q=propuesta.split(':');n=q[0];giro0=a+CODIGO[PREFERIR.get(n,'S')]+(float(q[1])if len(q)>1 else 0)
   d=next(proponer(self,n,[x,z],giro0,radio),None)
   if d is None:continue
   if n in EXTRA:
    d['uso']='servicio';d['destino']=EXTRA[n][3];d['suelo_util']=EXTRA[n][1] is not None
   if ref=='SV-E02' and n=='v2':
    # Una esquina de la solera de servicios toca la cara diagonal, 10.6 mm sobre el piso.
    ajuste=.031
    d['y']+=ajuste;d['piso']+=ajuste;d['origen'][1]+=ajuste;d['matrix'][10]+=ajuste
    d['desde_suelo']=[h-ajuste for h in d['desde_suelo']]
    d['escalon']=float(max(abs(elev(d['p']+np.asarray(CAT[n]['salidas'])[:,:2]@giro(d['a']))-d['y'])))
    assert d['escalon']<.1 and min(d['desde_suelo'])>-.23
   d.update(ref=ref,objetivo=[x,z],rumbo=giro0)
   self.l.append(d);self.actualizar()
   return d
class Red(BaseRed):
 def __init__(self,c,li):
  # Sólo admitimos una calle cuando enlaza con la red exterior. Se incluyen caminos y arcenes.
  self.c=c;self.li=li
  obj=[casco(d)for d in li]+([c.solar]if c.r else [])
  obj.extend([g for j,(t,g)in c.s.fijos.items()if g.distance(sh.Point(c.o))<204 and t!='calzada'])
  obj.extend([g for g in celdas(c.s)if g.distance(sh.Point(c.o))<202])
  if c.k in ('PE','PL','SL'):obj.extend(g for g in raices(c.s,'puerta')if g.distance(sh.Point(c.o))<154)
  self.avenidas=[g for _,w,g in c.ejes]+[g for g in c.caminos if g in c.validas and g.distance(sh.Point(c.o))<155]
  self.test=sh.STRtree([g.buffer(.85,quad_segs=5)for g in obj])
  self.acera=sh.STRtree([g.buffer(.67,quad_segs=5)for g in obj])
  self.cantos=np.vstack([sh.get_coordinates(g.buffer(1.48,quad_segs=2).simplify(.34))[:-1]for g in obj if g.geom_type=='Polygon'and g.area>2.2])
  i=self.test.query(sh.points(self.cantos),predicate='intersects')[0]
  self.cantos=np.delete(self.cantos,np.unique(i),axis=0)
  self.ind=cKDTree(self.cantos)
  self.sombra=sh.union_all(c.plazas+c.franjas)
 def ruta(self,a,b):
  vec=un(b-a);pt=a+vec*.25
  x=a+vec*2.
  if not limpio(sh.Point(x),self.test):x=a+vec*1.68
  pts=[x]+list(self.cantos[self.ind.query_ball_point(x,36.)])
  seen=set();cost={0:0.};queue=[(0.,0,(0,))];best=None
  arr=np.array(pts)
  while queue:
   d,j,prev=heapq.heappop(queue)
   if j in seen:continue
   if best is not None and d>best[0]:break
   seen.add(j);pos=arr[j]
   options=self.opciones(pos)
   for dl,i,y in options:
    if best is not None and d+dl>best[0]:break
    if dl<.012:continue
    li=dotline(pos,y)
    if not limpio(li,self.test):continue
    guion=np.vstack([pt,*arr[list(prev)],y]);real=gira(guion)
    if not limpio(sh.LineString(real[1:]).difference(sh.Point(a).buffer(1.53)),self.acera):real=recortar(guion)
    if len(real)<2:continue
    g=sh.LineString(real);grade=escalon(g)
    if grade>.21:continue
    score=d+dl+4.*grade+(.82 if i>=len(self.c.ejes)else 0)
    if best is None or score<best[0]:best=score,i,real,grade
    if len(prev)==1 and score<8:return best
   if best is not None and len(prev)==1 and best[0]<10:return best
   dist=norm(pos-arr)
   for h in np.flatnonzero((dist<17.)&(dist>.3)):
    if h in seen:continue
    dd=d+dist[h]+.46
    if dd>=cost.get(h,58.)or (best is not None and dd>=best[0]):continue
    if not limpio(dotline(pos,arr[h]),self.test):continue
    cost[h]=dd;heapq.heappush(queue,(dd,int(h),prev+(int(h),)))
  return best
def muestra(c,li):
 a=sh.STRtree([casco(d)for d in li])
 obs=sh.STRtree([g for t,g in c.s.fijos.values()if t!='calzada']+([c.solar]if c.r else []))
 retos=[]
 for i,d in enumerate(li):
  for b in d.get('accesos',[]):
   g=sh.LineString(b['p'])
   if any(j!=i for j in a.query(g,predicate='dwithin',distance=.67))or obs.query(g,predicate='dwithin',distance=.67).size:retos.append(d['ref']+'-'+str(b['orden']))
 return retos
def lote(pa):
 k,dest,modo=pa;c=Barrio(k)
 if c.critica():raise RuntimeError((k,c.critica()))
 l=[];mal=[];notas=[]
 for i,sp in enumerate(MESAS.get(k,[]),1):
  if not sp:continue
  d=c.poner(i,*sp)
  if d:l.append(d)
  else:mal.append(str(i)+'='+sp[0])
 if l and modo!='sitio':
  with contextlib.redirect_stdout(io.StringIO()) as buff:
   try:Red(c,l).casas()
   except AssertionError as ex:notas.append(str(ex))
  notas+=buff.getvalue().strip().splitlines()
  largos=[d['ref']for d in l if len(d.get('accesos',[]))!=len(d['salidas'])]
  if largos:notas.append('puertas '+','.join(largos))
  retos=muestra(c,l)
  if retos:notas.append('obstáculo '+','.join(retos))
  if modo=='cerrar':assert not (largos or retos or mal),(k,notas,mal)
 if modo=='cerrar' or dest!='-':
  if dest!='-':save(T/dest/(k+'.json'),l)
 f=T/'bocetos'/('planta'+k+'.png')
 dibujo(k,550,180 if k=='TO' else 120 if k in K and k not in ALDEAS else 60,c,l).save(f)
 ne=sum(len(d.get('accesos',[]))for d in l)
 exc=max([b['dist'] for d in l for b in d.get('accesos',[])]or[0])
 return k+'  '+str(len(l))+' · '+str(ne)+' / '+str(round(exc,1))+' m   '+(' '.join(d['n']for d in l))+'  '+('Falta '+', '.join(mal)if mal else '')+' '+str(notas or '')
def paralelo(fun,datos,hilos=3):
 if hilos==1 or len(datos)<2:
  for dato in datos:print(fun(dato),flush=True)
 else:
  with ProcessPoolExecutor(max_workers=min(hilos,len(datos)))as pool:
   for t in pool.map(fun,datos):print(t,flush=True)
def paneles(ks,base='planta',nombre='lote',caja='bocetos'):
 from PIL import Image
 for i in range(1,len(GRUPO)+1):
  li=zona(i)
  if not any(k in ks for k in li) or not all((T/caja/(base+k+'.png')).exists()for k in li):continue
  m=2 if len(li)!=3 else 3
  im=Image.new('RGB',(m*550,math.ceil(len(li)/m)*550))
  for j,k in enumerate(li):
   with Image.open(T/caja/(base+k+'.png'))as p:im.paste(p,((j%m)*550,j//m*550))
  im.save(T/caja/(nombre+str(i)+'.png'))
if __name__=='__main__':
 ks=bloques(sys.argv[3:])
 paralelo(lote,[(k,sys.argv[2],sys.argv[1])for k in ks])
 paneles(ks)
