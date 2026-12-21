"""Una parcela tiene intención, frente y tipología. Solo se corrige el asiento dentro de su manzana."""
from calles_z import *
CAT=read(T/'datos/portales.json')
def uso(n):
 if n.startswith('b'):return 'bloque'
 if n!='pub' and n.startswith(('p','w','v')):return 'casa'
 if n in ('tienda','pub'):return 'tienda'
 if n in ('of','cab'):return 'servicio'
 return 'taller'
def casco(d):return sh.from_wkb(d['casco'])
def paso(d,margen=1.04):return [sh.LineString(q).buffer(margen,quad_segs=5)for q in d['salidas']]
def trans(a):return np.array([giro(q)for q in a])
def exterior(d):
 f=forma(d['path'])
 assert f.sha==d['sha']
 return sh.convex_hull(sh.multipoints(np.vstack([f.mundo(d['matrix'],v)[:,::2]for v in ('G','V')if v in f.v]))).simplify(.015)
def intgr(v):
 g=sh.Polygon(v)
 return np.vstack([v,tomar(g.exterior,2.1),np.array(g.centroid.coords)])
def proponer(s,n,p,a,radio):
 d=CAT[n];an,pr=d['bb'];u=uso(n);cn=s.o+np.array(p)
 # Malla en espiral con el primer punto exactamente en el lugar proyectado.
 j=np.arange(1+round(radio**2*5.2));theta=j*2.39996323
 dist=np.sqrt(j/max(1,len(j)-1))*radio
 ps=cn+np.stack([np.cos(theta),np.sin(theta)],-1)*dist[:,None]
 da=np.array([0.,-2.6,2.6,-5.7,5.7])
 ps=np.repeat(ps,len(da),0)
 ang=a+np.tile(da,len(j))
 rt=np.tile(trans(da+a),(len(j),1,1))
 def mundo(local):return ps[:,None,:]+np.asarray(local)@rt
 door=np.array(d['salidas'])
 pi=intgr(d['pisada']);pj=intgr(d['base'])
 doorpts=door[:,:2]
 ha=elev(mundo(doorpts));hs=elev(mundo(pi));hb=elev(mundo(pj))
 ht=elev(ps);v0=ha.mean(1)*.72+.28*ht
 y=np.maximum(hs.max(1)-d['piso']+.022,v0)
 low=(hb.min(1)-y);high=hb.max(1)-y;es=np.max(abs(ha-y[:,None]),axis=1)
 maxal=.37 if d['piso']>.48 else .235
 z0=min(.46,max(.036,d['profundidad']*.43))
 valid=(low>-z0)&(high<maxal)&(es<.133)&(np.abs(ht-y)<.23)&(hb.min(1)>1.23)
 # La cabina y los talleres de solera rasa quedan en las superficies más regulares.
 if n in ('rec','t2','gar','g3','w1'):valid&=(es<.129)&(low>-.19)
 if n=='rec':valid&=(low>-.048)&(high<.045)
 val=np.flatnonzero(valid)
 if not len(val):return
 pol=sh.polygons(ps[val,None,:]+np.array(d['pol'])@rt[val])
 ok=np.ones(len(pol),bool)
 for r in s.filtros:
  ids=np.flatnonzero(ok)
  if not len(ids):return
  ok[ids[r.query(pol[ids],predicate='intersects')[0]]]=False
 ii=val[ok]
 if not len(ii):return
 score=norm(ps[ii]-cn)*.64+np.abs(ang[ii]-a)*.135+np.abs(ht[ii]-y[ii])*9.8+(high[ii]-low[ii])*8.3+es[ii]*16.
 # Penalizar rodales densos. Es preferible ajustar una casa medio metro a desplazar un árbol grande.
 n0=s.s.arb.query_ball_point(ps[ii],max(an,pr)*.49,return_length=True)
 score+=n0*.093
 for loc in score.argsort()[:32]:
  jj=ii[loc]
  pt=ps[jj];r=rt[jj];al=float(y[jj])
  pa=pt+doorpts@r;lado=door[:,2:]@r
  de=np.stack([pa-.38*lado,pa+2.25*lado],1)
  if any(s.libres.query(sh.LineString(ln),predicate='dwithin',distance=.97).size for ln in de):continue
  # Matriz WRP en precisión simple. El centro publicado por el modelo se reincorpora tras la rotación.
  rr=mat(ang[jj]);orig=np.array([pt[0],al,pt[1]])-np.array(d['cen'])@rr
  m=np.r_[rr.ravel(),orig+np.array(d['c'])@rr].astype('<f4')
  yield dict(k=s.k,n=n,uso=u,path=d['path'],sha=d['sha'],matrix=m,p=pt,y=al,a=float(ang[jj]),origen=orig,
   casco=sh.to_wkb(sh.Polygon(pt+np.asarray(d['pol'])@r),hex=True),salidas=de,desde_suelo=[float(low[jj]),float(high[jj])],
   escalon=float(es[jj]),piso=float(d['piso']+al),ajuste=float(score[loc]))
class Barrio(Ciudad):
 def __init__(self,k):
  super().__init__(k);self.l=[]
  self.base=obstaculos(self.s)+[self.solar.buffer(1.7)]+[g.buffer(1.17)for g in self.plazas]+[g.buffer(1.35)for g in self.franjas]
  self.peat=[g for j,(t,g)in self.s.fijos.items()if t!='calzada']+[self.solar]+list(celdas(self.s))
  self.ob=sh.STRtree(self.base);self.actualizar()
 def actualizar(self):
  self.libres=sh.STRtree(self.peat+[casco(d)for d in self.l])
  self.filtros=[self.ob]
  if self.l:self.filtros.append(sh.STRtree([casco(d).buffer(2.04 if self.k!='N'else 1.78,quad_segs=4)for d in self.l]+[g for d in self.l for g in paso(d,1.15)]))
 def agregar(self,ref,cl,x,z,a,radio=6.4):
  for j,nn in enumerate(cl.split('/')):
   q=nn.split(':');n=q[0];ad=a+(float(q[1])if len(q)>1 else 0.)
   d=next(proponer(self,n,[x,z],ad,radio),None)
   if d is not None:
    d['ref']=self.k+'-E%02d'%ref;self.l.append(d);self.actualizar()
    print(d['ref'],n,*np.round(d['p']-self.o,2),round(d['a'],1),'cm',round(100*d['escalon']),flush=True)
    return True
  print('FALTA',self.k,ref,cl,x,z,flush=True)
  return False
def construir(k,config):
 c=Barrio(k)
 for i,line in enumerate(config[k]):c.agregar(i+1,*line)
 return c
