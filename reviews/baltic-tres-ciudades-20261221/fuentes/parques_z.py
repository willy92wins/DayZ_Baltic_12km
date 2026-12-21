"""Despeje de pasos, reserva de copas y reconstrucción del borde de bosque por especie."""
from patios_z import *
from verde_b import Huerto,tipo_veg
PLANTAS={
 'G':[(18,-18,9),(12,-23,14),(18,-6,9),(18,-4,23),(12,18,32),(18,9,47),(18,-19,52),(18,-1,53),(12,31,9),(59,-37,-59),(61,28,-43),(59,26,-100),(18,3,-92),(12,-49,-103),(18,-33,-88),(20,-7,26),(20,9,9)],
 'L':[(18,-22,61),(18,-67,47),(18,-40,46),(12,-7,66),(18,-57,59),(12,-123,91),(59,-63,0),(61,-44,17),(59,-108,10),(18,-3,92),(18,-21,87),(12,-91,89),(20,-80,50)],
 'N':[(18,-119,38),(12,-75,45),(18,-97,31),(18,-84,30),(18,-72,67),(12,-146,51),(18,-118,73),(18,-103,85),(61,-110,-7),(59,-135,-29),(61,-157,86),(18,-36,23),(20,-119,44)]}
def margenes(r):
 x,y,z=r[:,0],r[:,1],r[:,2]
 return np.stack([np.maximum.reduce([x,y,z])+.27,np.maximum(x,.81*y)+.41,np.maximum(x,.76*y)+.36,np.maximum(x,y*.88)+.62],1)
class Parque(Huerto):
 def __init__(self,k,origen):
  self.c=c=Ciudad(k);self.s=s=c.s
  path=T/origen;datos=read(path/'plano.json')
  self.cas=cas=read(T/datos['parcela']/(k+'.json'));self.det=det=read(path/(k+'.json'))
  masas=[casco(d)for d in cas]+[casco(d)for d in det if d['clase_urbana']=='anexo']+[c.solar]
  pasos=[g for d in cas for g in paso(d)]+[sh.LineString(b['p']).buffer(.85)for d in cas for b in d['accesos']]+[g for d in det for g in salidas_obj(d)]
  puertas=[casco(d)for d in det if d['clase_urbana']!='anexo']
  viales=[*c.franjas,*c.plazas]
  self.zonas=[sh.STRtree(g)for g in (masas,pasos,puertas,viales)]
  self.zona=sh.STRtree([g.buffer(RETIRO[t]+.39)for t,g in s.vias]+[g.buffer(1.02)for j,(t,g)in s.fijos.items()]+list(celdas(s))+[g.buffer(1.52)for g in previos(k)])
  self.corte=sh.STRtree([g for t,g in s.vias if t in ('tren','principales','carreteras')]+[g for j,(t,g)in s.fijos.items()if t=='ribera'])
  self.interior=sh.convex_hull(sh.multipoints(np.array([d['p']for d in cas]+[c.r.p]))).buffer(8.7)
  self.dic=collections.defaultdict(list)
  self.rasgos=d=self.analiza(s.xz,s.rad)
  self.mover=np.flatnonzero(d.min(1)<0)
  cambios=set(self.mover)
  for i,q in enumerate(s.xz):
   if i not in cambios:self.ins(q,s.rad[i],s.tip[i])
 def analiza(self,xz,rad):
  d=np.full((len(rad),4),1000.);p=sh.points(xz);m=margenes(rad)
  for a,g in enumerate(self.zonas):
   (i,j),val=g.query_nearest(p,return_distance=True,max_distance=17.,all_matches=False)
   d[i,a]=val-m[i,a]
  return d
 def buscar_ajuste(self,uid,prefer,md,i=None):
  s=self.s;nueva=i is None
  r=tipo_veg(md)if nueva else s.rad[i];tip=ca.GR[md]['tipo'];orig=prefer
  dist=margenes(r[None])[0]
  gen=np.random.default_rng(uid*91+71)
  rings=[(.1,5.3,112),(4.5,8.8,94)]if nueva else[(1.2,12.,88),(10.,23.,122),(18.,34.,168),(31.,49.,194),(43.,70.,222),(68.,91.,255),(90.,127.,360)]
  arbol=tip in ('conifera','frondosa')
  for lo,hi,n in rings:
   ang=np.arange(n)*2.39996323+gen.uniform(-np.pi,np.pi)
   radius=np.sqrt(np.linspace(lo*lo,hi*hi,n))
   q=orig+np.stack([np.cos(ang),np.sin(ang)],1)*radius[:,None]
   valid=(norm(q-s.p)<239.)&(calidad(q)==0)&(elev(q)>1.24)
   q=q[valid]
   if not len(q):continue
   ps=sh.points(q)
   take=np.ones(len(ps),bool)
   near=self.zona.query(ps,predicate='dwithin',distance=max(.5,r[0],.85*r[1])+.18)
   take[near[0]]=False
   if not nueva and (arbol or tip=='tronco'):
    take&=~sh.contains_xy(self.interior,q[:,0],q[:,1])
   for g,l in zip(self.zonas,dist):
    js=np.flatnonzero(take)
    if not len(js):break
    hit=g.query(ps[js],predicate='dwithin',distance=l+(.25 if nueva else .19))
    take[js[hit[0]]]=False
   q=q[take]
   if not len(q):continue
   y=elev(q);refv=elev(orig)
   jj=1.34 if tip!='tronco'else min(max(1.48,r[1]),4.5)
   grad=np.ptp(elev(q[:,None,:]+jj*np.array([[1,0],[0,-1],[-1,0],[0,1.]])),axis=1)
   sc=norm(q-orig)+np.abs(y-refv)*3.76+grad*7+gen.random(len(q))*2.7
   for j in np.argsort(sc):
    pt=q[j]
    if grad[j]>(.325 if tip=='tronco'else .72)or self.invade(pt,r,tip,nueva):continue
    if not nueva:
     li=sh.LineString([pt,orig])
     if self.corte.query(li,predicate='intersects').size:continue
     mid=np.linspace(orig,pt,2+round(li.length/1.58))
     if elev(mid).min()<1.04 or np.any(calidad(mid)&3):continue
    o=np.array([pt[0],float(y[j]),pt[1]])
    if nueva:
     rot=mat(gen.uniform(-180,180));mi=np.r_[rot.ravel(),o+np.asarray(ca.GR[md]['centro'])@rot].astype('<f4')
    else:
     mi=s.verde[i]['matrix'].copy()
     mi[9:]=o+np.array(ca.GR[md]['centro'])@mi[:9].astype(float).reshape(3,3)
    self.ins(pt,r,tip)
    return dict(k=s.k,path=N[md],sha=ca.GR[md]['sha'],raiz=o,matrix=mi,especie=tip)
  if not nueva:raise RuntimeError(('Sin trasplante',s.k,i,uid,orig,tip,r))
 def preparar(self):
  s=self.s;cl=s.k;mov=[];mas=[]
  for i,(md,x,z)in enumerate(PLANTAS[cl]):
   t=self.buscar_ajuste(ord(cl)*317+i,s.p+[x,z],md)
   if t:mas.append(dict(t,ref=cl+'-V%02d'%i,uso='vegetación'))
  for i in sorted(self.mover,key=lambda i:(-s.rad[i,2],int(s.verde[i]['ids']))):
   ob=s.verde[i];uid=int(ob['ids'])
   assert not calidad(s.xz[i]),(cl,i,uid,N[ob['model']],s.xz[i]-s.p,self.rasgos[i],calidad(s.xz[i]))
   t=self.buscar_ajuste(uid,s.xz[i],int(ob['model']),i)
   mov.append(dict(t,ref=cl+'-T'+str(uid),uso='trasplante',id=uid,indice=int(s.ids[i]),antes=ob['matrix'],raiz_anterior=s.pts[i],distancia=norm(t['raiz'][::2]-s.xz[i]),motivo=('fachada','acceso','patio','calle')[self.rasgos[i].argmin()]))
  print(cl,'traslados',len(mov),'plantación',len(mas),'distancia',np.round(np.percentile([d['distancia']for d in mov],[50,95,100]),1),flush=True)
  return dict(altas=self.cas+self.det+mas,cambios=mov)
def trabajar(fase,dest,ks):
 for k in ks:
  p=Parque(k,fase);print(k,'mover',len(p.mover),'sobre',len(p.s.ids),'protegidos',int(np.count_nonzero(calidad(p.s.xz[p.mover]))),flush=True)
  if dest!='estudio':save(T/dest/(k+'.json'),p.preparar())
if __name__=='__main__':trabajar(*sys.argv[1:3],sys.argv[3]if len(sys.argv)>3 else K)
