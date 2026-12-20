"""Trasplantes locales, por raíz real, sin sustituir especies ni cruzar carreteras o humedales."""
from jardines_b import *
def distancias(rad):
 arbol=rad[:,2];fis=rad[:,0];hojas=rad[:,1]
 return np.stack([np.maximum.reduce([arbol,fis,hojas])+.26,np.maximum(fis,hojas*.84)+1.08,np.maximum(hojas*.74,fis)+.4],axis=1)
def tipo_veg(i):
 a=ca.GR[i]
 return np.array([a['radio'],a['radioV'],a['copa']])
def arbolado(k):
 if k=='L0000':return [59,12,57,59,57,18,8,57,18,59,20,20,57,18,20]
 if k=='L0104':return [18,59,20,57,18,59,57]
 if BARRIO[k]['tema']=='huerto':return [59,59]
 if k in ('L0126','L0142','L0105','L0708'):return [18,57]
 return []
class Huerto:
 def __init__(self,k,casas,piezas):
  s=self.s=Solar(k)
  self.casas=casas
  a,b=cuerpos(casas);detalle=sh.union_all([exterior(p)for p in piezas])
  self.modos=[a,b,detalle]
  self.zona=sh.STRtree([g.buffer(RETIRO[t]+.39)for t,g in s.vias]+[g.buffer(.92)for j,(t,g)in s.fijos.items()]+list(celdas(s))+([sh.Point(HITOS[k]).buffer(15.)]if k in HITOS else[]))
  self.corte=sh.STRtree([g for t,g in s.vias if t in ('tren','principales','carreteras')]+[g for j,(t,g)in s.fijos.items()if t=='ribera'])
  self.zona_casa=sh.STRtree([a,b,detalle])
  p=sh.points(s.xz);r=distancias(s.rad)
  d=np.column_stack([sh.distance(p,g) if not g.is_empty else np.full(len(p),1.e4)for g in self.modos])-r
  self.mover=np.flatnonzero(d.min(axis=1)<0)
  self.rasgos=d
  self.dic=collections.defaultdict(list)
  mov=set(self.mover)
  for j,pt in enumerate(s.xz):
   if j not in mov:self.ins(pt,s.rad[j],s.tip[j])
 def clave(self,q):return tuple(np.floor(q/6.).astype(int))
 def ins(self,q,r,tip):self.dic[self.clave(q)].append((q,r,tip))
 def invade(self,q,r,tip,nueva):
  u,v=self.clave(q)
  if nueva:a,b=2.,1.16
  else:a,b=1.38,.83
  arb=tip in ('conifera','frondosa')
  for i in range(u-1,u+2):
   for j in range(v-1,v+2):
    for p,s,t in self.dic.get((i,j),()):
     if abs(p[0]-q[0])>6. or abs(p[1]-q[1])>6.:continue
     otro=t in ('frondosa','conifera');radio=min(r[0],1.45)+min(s[0],1.45)+.2
     if arb and otro:radio=max(radio,min(5.,(r[2]+s[2])*(.67 if nueva else .5)),a)
     elif min(r[2],s[2])>.37:radio=max(radio,min(3.2,(r[2]+s[2])*.46),b)
     if (p[0]-q[0])**2+(p[1]-q[1])**2<radio**2:return True
  return False
 def buscar(self,i,uid,ref=None,vivero=None):
  s=self.s;nueva=ref is not None
  if nueva:
   mdl=vivero;d=self.casas[(i+int(s.k[1:]))%len(self.casas)];origen0=origen(d)
   r=tipo_veg(mdl);tipo=ca.GR[mdl]['tipo']
   f=giro(FRENTE[d['tipo'][1:]]+d['angulo']);pref=origen0+np.array([(-1 if i%2 else 1)*10.,-3.+(i%4)*2.])@f
   orig=pref
  else:
   mdl=int(s.verde[i]['model']);r=s.rad[i];orig=s.xz[i];tipo=s.tip[i]
   assert calidad(orig)==0,(s.k,uid,tipo,int(calidad(orig)))
  dr=distancias(r[None])[0]
  gen=np.random.default_rng(uid*91+71)
  rings=[(.3,8.2,110),(6.,13.,108)]if nueva else[(1.2,10.,85),(8.2,18.3,146),(15.,29.,207),(25.,42.,340),(40.,62.,451)]
  for lo,hi,n in rings:
   ang=np.arange(n)*2.39996323+gen.uniform(-np.pi,np.pi)
   radius=np.sqrt(np.linspace(lo*lo,hi*hi,n))
   q=orig+np.stack([np.cos(ang),np.sin(ang)],1)*radius[:,None]
   valid=(dist(q-s.p)<141.)&(calidad(q)==0)&(cot(q,H)>1.24)
   q=q[valid]
   if not len(q):continue
   ps=sh.points(q)
   near=self.zona.query(ps,predicate='dwithin',distance=max(.5,r[0],.85*r[1])+.18)
   take=np.ones(len(ps),bool);take[near[0]]=False
   for g,l in zip(self.modos,dr):
    if not g.is_empty:take&=sh.distance(g,ps)>(l+.48 if nueva else l+.17)
   q=q[take]
   if not len(q):continue
   y=cot(q,H);refv=cot(orig,H)
   jj=1.34 if tipo!='tronco'else min(max(1.48,r[1]),4.5)
   grad=np.ptp(cot(q[:,None,:]+jj*np.array([[1,0],[0,-1],[-1,0],[0,1.]]),H),axis=1)
   score=dist(q-orig)+np.abs(y-refv)*3.76+grad*7+gen.random(len(q))*2.7
   for j in np.argsort(score):
    pt=q[j]
    if grad[j]>(.325 if tipo=='tronco'else .72)or self.invade(pt,r,tipo,nueva):continue
    if not nueva:
     li=sh.LineString([pt,orig])
     if self.corte.query(li,predicate='intersects').size:continue
     mid=np.linspace(orig,pt,2+round(li.length/1.58))
     if cot(mid,H).min()<1.04 or np.any(calidad(mid)&3):continue
    o=np.array([pt[0],float(y[j]),pt[1]])
    if nueva:
     rot=mat(gen.uniform(-180,180));mi=np.r_[rot.ravel(),o+np.asarray(ca.GR[mdl]['centro'])@rot].astype('<f4')
    else:
     mi=s.verde[i]['matrix'].copy()
     mi[9:]=o+np.array(ca.GR[mdl]['centro'])@mi[:9].astype(float).reshape(3,3)
    self.ins(pt,r,tipo)
    return dict(k=s.k,path=N[mdl],sha=ca.GR[mdl]['sha'],raiz=o,matrix=mi,especie=tipo)
  if not nueva:raise RuntimeError(('Sin trasplante',s.k,i,uid,orig,tipo,r))
 def aplicar(self):
  s=self.s;trasplantes=[];altas=[]
  for i in sorted(self.mover,key=lambda i:(-self.s.rad[i,2],int(s.verde[i]['ids']))):
   ob=s.verde[i];uid=int(ob['ids'])
   t=self.buscar(i,uid)
   trasplantes.append(dict(t,id=uid,indice=int(s.ids[i]),antes=ob['matrix'],raiz_anterior=s.pts[i],distancia=dist(t['raiz'][::2]-s.xz[i]),motivo=('fachada','acceso','patio')[self.rasgos[i].argmin()]))
  for i,n in enumerate(arbolado(s.k)):
   t=self.buscar(i,136191*int(s.k[1:])+i,'huerto',n)
   if t:altas.append(dict(t,ref=s.k+'-v'+str(i),uso='vegetación'))
  return trasplantes,altas
def ejecutar(jardines,dest):
 grupos=read(T/jardines/'jardines.json');casas=read(T/grupos['lotes']/'viviendas.json');piezas=grupos['piezas']
 cambios=[];altas=[]
 for k in casas:
  x=Huerto(k,casas[k],piezas[k]);aj,al=x.aplicar()
  cambios.extend(aj);altas.extend(al)
  print(k,len(aj),len(al),round(max((i['distancia']for i in aj),default=0.),2),flush=True)
 print('Trasplantes',len(cambios),collections.Counter(x['motivo']for x in cambios),'frutales y bordes',len(altas),'media',np.round(np.mean([i['distancia']for i in cambios]),2))
 save(T/dest/'huerto.json',dict(jardines=jardines,cambios=cambios,altas=altas))
if __name__=='__main__':ejecutar(*sys.argv[1:])
