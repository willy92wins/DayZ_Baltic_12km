"""Despeje de pasos, reserva de copas y reconstrucción del borde de bosque por especie."""
from patios_n import *
from verde_b import Huerto,tipo_veg
# Los abedules y las especies de jardín aparecen en pequeños grupos, sin hileras clonadas.
# Se usan los índices de esta versión del catálogo, comprobados en base_n. El matorral es de porte bajo.
PLANTAS={
 'TO':[(18,-51,45),(12,-63,55),(18,-57,35),(18,-32,41),(20,-34,40),(12,-105,100),(59,-97,133),(61,-84,126),(20,-87,123),(18,-128,130)],
 'MG':[(12,-65,38),(59,-55,34),(18,-91,42),(20,-45,10),(18,15,-42),(18,14,-33),(61,28,-27)],
 'LB':[(12,-30,18),(18,-43,14),(18,-57,7),(61,60,8),(20,67,9),(59,48,35),(20,18,-34),(12,-38,-24)],
 'NA':[(12,-58,17),(12,-48,19),(18,-34,15),(18,-39,10),(18,-16,11),(20,-19,10),(59,14,18),(18,30,18),(18,57,9),(61,74,25),(12,108,19),(18,-60,40)],
 'IV':[(18,-15,29),(18,-25,27),(20,-34,13),(61,38,33),(12,52,30)],
 'NJ':[(18,-7,-45),(12,49,6),(61,53,29),(20,30,34)],
 'SI':[(18,59,-23),(18,58,-16),(20,54,-8),(12,31,-13),(12,-28,-36),(61,-23,-39)],
 'SL':[(12,71,-4),(18,59,9),(18,75,13),(61,22,-45),(20,31,-46),(59,-29,14),(18,-25,19)],
 'GD':[(18,-34,38),(12,-52,32),(20,-57,38),(18,-65,10),(61,-41,-34),(12,29,25),(18,17,28),(59,12,17)],
 'SO':[(12,22,57),(12,-11,60),(18,-20,56),(20,9,53),(59,-41,24),(12,-39,-9),(61,-44,-19),(18,-48,-22)],
 'PE':[(18,24,-14),(18,22,-4),(18,22,8),(18,19,20),(12,35,23),(59,43,20),(18,60,21),(18,74,25),(20,69,24),(18,45,46),(12,59,46),(61,-26,40),(20,-23,41)],
 'KR':[(59,-39,25),(12,-48,31),(18,-67,32),(20,-65,29)],
 'SE':[(18,-26,-34),(18,-19,-35),(59,2,12),(12,21,36),(61,17,54)],
 'SH':[(18,-44,-28),(12,-19,-31),(20,-25,-33),(12,6,-14),(61,19,-28)],
 'KI':[(12,32,-32),(61,29,-36),(18,15,-18),(20,14,-22),(18,-14,-21)],
 'VS':[(59,16,27),(18,32,31),(18,41,33),(20,47,45),(61,-20,-34)],
 'NI':[(18,28,-2),(18,34,-8),(20,33,-7),(12,51,-42),(61,-9,-38)],
 'VO':[(12,-86,-2),(18,-91,27),(59,-63,18),(18,-67,16),(20,-4,45),(61,-1,50)],
 'BV':[(18,-27,-12),(12,-27,-6),(20,-44,-31)],
 'VY':[(18,-27,34),(18,-15,40),(59,13,39),(20,19,44)],
 'SV':[(61,-63,-64),(12,-52,-68),(18,-28,-39),(20,-21,-32),(59,20,37)],
 'PL':[(12,-32,-12),(18,-25,-36),(20,-46,-26),(18,-33,9)],
 'SK':[(20,-40,42),(59,-35,44),(12,-21,25),(18,-52,-4)],
 'BA':[(18,-23,-23),(59,-45,-18),(61,37,44),(20,40,47),(18,50,37)],
 'KS':[(12,-44,-12),(18,-28,-18),(18,-57,-19),(59,-63,-25)],
 'PU':[(18,-18,56),(18,-7,57),(18,2,57),(18,13,58),(12,-30,72),(20,-26,69),(12,-28,31),(61,-23,37),(59,30,39),(20,28,40)],
 'P03':[(12,12,2),(18,27,6),(12,39,-6),(20,43,-9)],
 'P12':[(20,10,-8),(18,9,-2),(18,22,20)],
 'P21':[(18,-18,19),(12,-26,8)],'P25':[(18,-1,14),(18,-11,14),(12,-18,13)]}
def margenes(r):
 x,y,z=r[:,0],r[:,1],r[:,2]
 return np.stack([np.maximum.reduce([x,y,z])+.27,np.maximum(x,.81*y)+.41,np.maximum(x,.76*y)+.36,np.maximum(x,y*.88)+.62],1)
class Parque(Huerto):
 def __init__(self,k,origen):
  self.c=c=Ciudad(k);self.s=s=c.s
  path=T/origen;datos=read(path/'plano.json')
  self.cas=cas=read(T/datos['parcela']/(k+'.json'));self.det=det=read(path/(k+'.json'))
  masas=[casco(d)for d in cas]+[casco(d)for d in det if d['clase_urbana']=='anexo']+[c.solar]+especial(k)
  pasos=[g for d in cas for g in paso(d)]+[sh.LineString(b['p']).buffer(.85)for d in cas for b in d['accesos']]+[g for d in det for g in salidas_obj(d)]
  puertas=[casco(d)for d in det if d['clase_urbana']not in ('anexo','atraque')]
  viales=[*c.franjas,*c.plazas]
  self.zonas=[sh.STRtree(g)for g in (masas,pasos,puertas,viales)]
  self.ribera=sh.STRtree(eje_agua(k))
  self.vecinos=[p for k2,p in O.items()if k2!=k and norm(p-s.p)<432.]
  self.zona=sh.STRtree([g.buffer(.89)for g in eje_agua(k)]+[casco(d).buffer(1.25)for d in det if d['clase_urbana']=='atraque']+[g.buffer(RETIRO[t]+.39)for t,g in s.vias]+[g.buffer(1.02)for j,(t,g)in s.fijos.items()]+list(celdas(s))+[g.buffer(1.52)for g in previos(k)])
  self.corte=sh.STRtree([g for t,g in s.vias if t in ('tren','principales','carreteras')]+[g for j,(t,g)in s.fijos.items()if t=='ribera'])
  self.interior=sh.convex_hull(sh.multipoints(np.array([d['p']for d in cas]+([c.r.p]if c.r else [c.o])))).buffer(8.7)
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
  # En la senda a la lancha se mide el tronco y la parte baja. No se despeja la copa completa ni el carrizal.
  if len(self.ribera):
   (i,j),val=self.ribera.query_nearest(p,return_distance=True,max_distance=17.,all_matches=False)
   ancho=np.maximum(rad[i,0],rad[i,1]*.78)
   d[i,1]=np.minimum(d[i,1],val-ancho-.76)
  return d
 def buscar_ajuste(self,uid,prefer,md,i=None):
  s=self.s;nueva=i is None
  r=tipo_veg(md)if nueva else s.rad[i];tip=ca.GR[md]['tipo'];orig=prefer
  dist=margenes(r[None])[0]
  gen=np.random.default_rng(uid*91+71)
  rings=[(.1,5.3,112),(4.5,8.8,94)]if nueva else[(1.2,12.,88),(10.,23.,122),(18.,34.,168),(31.,49.,194),(43.,70.,222),(68.,91.,255),(90.,127.,360)]
  arbol=tip in ('conifera','frondosa')
  if not nueva:rings.extend([(5.,91.,1952),(62.,129.,2824),(110.,172.,2720)])
  if not nueva and s.k=='TO' and tip=='tronco':
   # Ribazo diagonal entre cauce y vía. Buscar a paso fino antes de alejar el tronco entre rodales.
   rings.insert(6,(0.,0.,0))
  for lo,hi,n in rings:
   ang=np.arange(n)*2.39996323+gen.uniform(-np.pi,np.pi)
   radius=np.sqrt(np.linspace(lo*lo,hi*hi,n))
   q=orig+np.stack([np.cos(ang),np.sin(ang)],1)*radius[:,None]
   if not n:
    q=s.p+np.array([-41.,95.])+malla(252.,188.,.73)
   valid=(norm(q-s.p)<206.)&(calidad(q)==0)&(elev(q)>1.24)
   for p in self.vecinos:valid&=norm(q-p)>norm(q-s.p)+8.
   q=q[valid]
   if not len(q):continue
   ps=sh.points(q)
   take=np.ones(len(ps),bool)
   near=self.zona.query(ps,predicate='dwithin',distance=max(.5,r[0],.85*r[1])+.18)
   take[near[0]]=False
   if not nueva and (arbol or (tip=='tronco' and n)):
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
   if tip=='tronco' and not n:
    # Permitir el lindero posterior de una finca cuando la vía y el humedal rodean la arboleda.
    sc+=sh.contains_xy(self.interior,q[:,0],q[:,1])*12.
   for j in np.argsort(sc):
    pt=q[j]
    if grad[j]>(.325 if tip=='tronco'else .72)or self.invade(pt,r,tip,nueva):continue
    if not nueva:
     li=sh.LineString([pt,orig])
     if self.corte.query(li,predicate='intersects').size:continue
     mid=np.linspace(orig,pt,1+math.ceil(li.length/.5))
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
  for i,(md,x,z)in enumerate(PLANTAS.get(cl,[])):
   t=self.buscar_ajuste((BLOQUE.index(cl)+100)*317+i,s.p+[x,z],md)
   if t:mas.append(dict(t,ref=cl+'-V%02d'%i,uso='vegetación'))
  for i in sorted(self.mover,key=lambda i:(0 if s.verde[i]['ids']==17470832 else 1,-s.rad[i,2],int(s.verde[i]['ids']))):
   ob=s.verde[i];uid=int(ob['ids'])
   assert not calidad(s.xz[i]),(cl,i,uid,N[ob['model']],s.xz[i]-s.p,self.rasgos[i],calidad(s.xz[i]))
   t=self.buscar_ajuste(uid,s.xz[i],int(ob['model']),i)
   mov.append(dict(t,ref=cl+'-T'+str(uid),uso='trasplante',id=uid,indice=int(s.ids[i]),antes=ob['matrix'],raiz_anterior=s.pts[i],distancia=norm(t['raiz'][::2]-s.xz[i]),motivo=('fachada','acceso','patio','calle')[self.rasgos[i].argmin()]))
  print(cl,'traslados',len(mov),'plantación',len(mas),'distancia',np.round(np.percentile([d['distancia']for d in mov],[50,95,100]),1)if mov else [],flush=True)
  return dict(altas=self.cas+self.det+mas,cambios=mov)
def pieza(t):
 k,fase,dest=t
 p=Parque(k,fase);s=p.s
 pr=p.mover[calidad(s.xz[p.mover])>0]
 d=[(int(i),int(s.verde[i]['ids']),s.tip[i],np.round(s.xz[i]-s.p,1).tolist(),np.round(p.rasgos[i],1).tolist(),int(calidad(s.xz[i])))for i in pr]
 if dest!='estudio' and not len(pr):
  try:save(T/dest/(k+'.json'),p.preparar())
  except RuntimeError as err:return 'PENDIENTE '+k+' '+str(err)
 return f'{k} mover {len(p.mover)} de {len(s.ids)} protegidos {d}'
def trabajar(fase,dest,ks):
 paralelo(pieza,[(k,fase,dest)for k in ks])
 if dest!='estudio' and set(ks)==set(BLOQUE):
  faltan=[k for k in ks if not (T/dest/(k+'.json')).exists()]
  assert not faltan,faltan
  save(T/dest/'plano.json',dict(origen=fase))
if __name__=='__main__':trabajar(*sys.argv[1:3],bloques(sys.argv[3:])if sys.argv[3:]else BLOQUE)
