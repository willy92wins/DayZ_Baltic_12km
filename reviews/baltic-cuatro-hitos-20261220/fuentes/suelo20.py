"""Sustituir hierba por grava solo en pasos, apoyos y dos salas de trabajo. Mantener el tono local."""
from cuatro import *
import suelo_calle_k as sk
from trazas20 import *
from huellas20 import huellas,teselas
from banqueta20 import previo
PAR={(5,13),(6,13),(5,14),(6,14),(11,8),(11,9),(12,8),(12,9),(27,8),(3,23),(28,4),(28,5),(13,8),(13,9),(27,4),(27,5)}|teselas(huellas(),sk.ancho)
@lru_cache(None)
def capas():
 d={};ta=table(BASE/PBO)[1]
 todo=PAR|{(i+u,j+v)for i,j in PAR for u,v in ((1,0),(-1,0),(0,1),(0,-1))}
 with (BASE/PBO).open('rb') as f:
  for i,j in sorted(todo):
   if (i,j)in PAR:
    mat,=[k for k in ta if k.startswith(f'data/layers/p_{i:03d}-{j:03d}_')]
    raw=get(f,ta[mat])
    names=[x.decode('ascii').split(chr(92))[-1] for x in re.findall(rb'[A-Za-z0-9_\\./]+[.]paa',raw)]
    assert names[1]==f'm_{i:03d}_{j:03d}_lca.paa'
    assert names[2::2]==[f'cp_{n}_nopx.paa'for n in ('gravel','conifer_common1','grass','grass_tall')]
   for t,e in [('m','lca'),('s','lco')]:
    n=f'data/layers/{t}_{i:03d}_{j:03d}_{e}.paa'
    d[i,j,t]=n,get(f,ta[n])
 return d
@lru_cache(None)
def zonas():
 r=[]
 def add(l,tag,pol,w,p,tono=(91.,81.,63.)):
  r.append((l.n+'-'+tag,pol,w,p,np.array(tono)))
 for l in (K,M,V,S,G,A,OES,EST):
  for j,(linea,w) in enumerate(senderos(l)):
   a=max(.77,.754*w)
   add(l,'pisada'+str(j),linea,a,1.05 if w>1.3 else .885)
  for j,b in enumerate({
    K:[[-2.8,-47.,2.8,-9.6],[-15.26,-22.,-3.74,-15.3],[-3.14,9.71,3.14,24.22]],
    M:[[-17.,-5.74,17.,5.74],[-6.,-10.55,6.,-5.5],[6.79,5.51,9.68,8.63],[16.36,8.8,20.36,10.69]],
    A:[[-8.37,-7.21,8.37,3.41],[-13.86,-6.69,13.86,-4.21]],
    V:[[-4.18,-2.74,4.2,2.77],[1.28,-5.78,3.56,-2.65]],
    S:[[-4.58,-5.38,4.58,6.45],[-2.4,-9.14,2.4,8.48]],
    OES:[[-5.58,-16.13,7.18,-7.711],[-5.612,-7.01,5.49,4.78],[-6.41,-18.32,-5.24,2.41]],
    EST:[[-6.42,-3.58,6.42,3.54],[-10.42,-2.719,-6.51,3.34],[7.94,-2.86,14.12,2.1],[12.72,.44,21.13,2.42]],
    G:[[-3.28,-3.85,3.28,3.84],[3.,-2.27,5.,-.26],[-2.54,-6.58,.65,-5.14]]}[l]):
   add(l,'suelo'+str(j),l.rect(b),.47,.89,(77.,72.,61.))
 add(OES,'desvío',OES.camino([[-6.688,-20.743],[-3.876,-19.517],[-2.15,-17.535]]),2.621,1.29,(68.,66.,59.))
 add(EST,'acera',EST.camino([[-9.299,-4.14],[-4.71,-4.332],[-1.88,-4.522],[4.606,-4.827],[6.774,-5.71]]),1.183,.914,(85.,86.,75.))
 add(S,'rodillos',S.camino([[0.,-8.25],[0.,-23.28]]),1.724,1.22,(101.,92.,74.))
 add(S,'estiba',S.camino([[-6.58,-3.48],[-6.42,3.75],[-5.58,6.87]]),.92,1.12)
 add(G,'oficio',G.camino([[2.,-6.46],[4.36,-4.98],[5.3,-1.45]]),.87,1.14)
 add(V,'baños',V.camino([[-11.55,2.37],[-9.84,.77],[-7.68,-1.051]]),1.25,1.14)
 return r+huellas()
@lru_cache(None)
def lineas():
 return sh.union_all([sh.LineString(q) for q in RED['tren'] if len(q)>1])
def pintar(i,j,ma,sa):
 X,_,_,Y=sk.ancho(i,j)
 x,y=np.meshgrid(X+np.arange(512)+.5,Y-np.arange(512)-.5)
 cerca=np.zeros_like(x,bool);rs=[]
 for tag,pol,w,p,rgb in zonas():
  a,b,c,d=pol.bounds
  m=(x>a-w-p-3.)&(x<c+w+p+3.)&(y>b-w-p-3.)&(y<d+w+p+3.)
  if not np.any(m):continue
  cerca|=m;rs.append((tag,pol,w,p,rgb))
 if not rs:
  return ma[:,:,:3],sa[:,:,:3],np.zeros(x.shape,'B'),x,y,np.zeros(x.shape,bool),{}
 w=np.zeros(x.shape,'B');test=np.zeros_like(w,bool)
 st=sa[:,:,:3].astype(float);masc=ma[:,:,:3].astype(float)
 mascaras={};a=x[cerca];d=y[cerca];pts=sh.points(a,d)
 v=.37*np.sin(.89*a+.57*d)+.43*np.sin(2.33*d-.49*a)+.46*np.cos(1.64*a+1.153*d)+.272*np.sin(2.68*d-1.42*a)
 n=.35*np.sin(.33*a+.147*d)+.37*np.cos(.17*a-.23*d)+.42*np.sin(.34*d-.18*a)
 alt=cot(np.c_[a,d],previo()[1]);veto=(alt<1.46)|sh.dwithin(lineas(),pts,2.53)
 peso=np.zeros(len(a));objetivo=st[cerca].copy()
 for tag,pol,w0,p,rgb in rs:
  dist=sh.distance(pol,pts)
  z=dist-(v*.256+n*.191)*sk.sat(dist*.88)
  q=sk.sat((w0+p-z)/p)
  q=np.where(veto|(q<.068),0.,q)
  tinte=rgb+v[:,None]*[4.,4.,3.]+n[:,None]*[6.,5.,4.]
  objetivo=np.where((q>=peso)[:,None],tinte,objetivo)
  peso=np.maximum(peso,q)
  tt=np.zeros_like(w,bool);tt[cerca]=(dist<w0*.56)&~veto
  if tt.any():mascaras[tag]=tt
  test|=tt
 st[cerca]+=(objetivo-st[cerca])*peso[:,None]*.83
 masc[cerca]*=1.-peso[:,None]
 w[cerca]=np.where(peso>.0,np.rint(12*peso)+1,0).astype('B')
 bc=test.reshape(128,4,128,4).any((1,3)).repeat(4,0).repeat(4,1)
 t=w[cerca];t[bc[cerca]&(t==0)&~veto]=1;w[cerca]=t
 assert not w[cerca][veto].any()
 if test.any():assert np.min(w[test])>=10
 return np.uint8(np.rint(masc).clip(0,255)),np.uint8(np.rint(st).clip(0,255)),w,x,y,test,mascaras
def preparar(root):
 sk.inputs=capas;sk.pintar=pintar
 sal={};meta={}
 for i,j in sorted(PAR):
  data,info=sk.componer(i,j);sal.update(data);meta.update(info)
 sk.dis.ctx['paa']=capas
 un=sk.dis.ctx['contrastar'](sal)
 dic=capas();assert un==5*sum((i+u,j+v,t)in dic for i,j,t in dic for u,v in ((1,0),(0,1)))
 for nombre,(bb,h)in sal.items():outdata(root/'capas'/nombre,bb)
 assert all(o['exterior']==0 for o in meta.values())
 save(root/'capas.json',dict(antes=PARENT,union=un,capas=meta))
 print('Capas',len(meta),'solapes',un,flush=True)
if __name__=='__main__':preparar(Z/sys.argv[1])
