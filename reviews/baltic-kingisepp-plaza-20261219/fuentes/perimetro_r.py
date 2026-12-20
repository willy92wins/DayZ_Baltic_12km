"""Hierba de motor y color a distancia. Misma rejilla, alfa y mip sin diferencias fuera de la zona."""
import plaza as b
from traza_r import *
import suelo_calle_k as anterior
from suelo_calle_k import dis,sat,ancho
from plaza import BD,T,ID0
@lru_cache(1)
def origen():
 d={};ta=table(BD/PBO)[1]
 with (BD/PBO).open('rb') as f:
  for i in range(8,12):
   for j in range(12,16):
    for t,e in [('m','lca'),('s','lco')]:
     n='data/layers/%s_%03d_%03d_%s.paa'%(t,i,j,e)
     bs=get(f,ta[n]);d[i,j,t]=n,bs
     if n in b.A['pbo'][PBO]['recursos']:assert code(bs)==b.A['pbo'][PBO]['recursos'][n]
 return d
@lru_cache(None)
def zonas():
 r=[]
 for p,k in ADIC.items():
  g=forma_local(k,manzanas(k))
  r.append((k,g,.81,.97,(78,73,60)))
  for j,(pts,w)in enumerate(caminos(p)):
   ps=np.asarray(pts)
   s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ps,axis=0),axis=1))]
   cur=CubicSpline(s,ps,bc_type='natural')
   q=cur(np.linspace(0,s[-1],87))
   r.append(('ramal'+p+str(j),sh.LineString(calle(k,q)),w*.763,1.33,(79,71,55)))
 # En el apoyo del banco y la parada el suelo de pastos era más ancho que el borde de la losa.
 for k,tag,x,y,X,Y,queda in [
  ('K01','banco',3.93,7.625,6.682,9.33,.98),('K01','estancia',-7.91,7.7,-4.88,9.23,.86),
  ('K01','parada',.54,-23.1,12.02,-17.35,.67),('K01','portal',-14.14,-20.3,-1.546,-18.111,.56),
  ('K01','carga',-17.26,2.77,-12.1,5.206,.33),('K01','fruta',-16.49,-8.2,-13.75,-4.52,.47),
  ('K02','sombra',-21.437,2.461,-14.634,4.267,.32),
  ('K02','tinglado',3.689,5.89,10.31,8.36,.63),
  ('K02','patio',-12.61,7.949,12.213,10.659,.78),
  ('K02','desvío',-4.05,10.063,4.163,12.04,.89)]:
  r.append((tag,forma_local(k,sh.box(x,y,X,Y)),queda,1.134,(71,65,52)))
 return r
def pintar(i,j,ma,sa):
 X,_,_,Y=ancho(i,j)
 x,y=np.meshgrid(X+np.arange(512)+.5,Y-np.arange(512)-.5)
 c1=(x>3614)&(x<3691)&(y>6832)&(y<6912)
 c2=(x>3918)&(x<3974)&(y>6822)&(y<6896)
 cerca=c1|c2
 w=np.zeros(x.shape,'B');test=np.zeros_like(w,bool)
 st=sa[:,:,:3].astype(float);masc=ma[:,:,:3].astype(float)
 mascaras={}
 if cerca.any():
  a=x[cerca];d=y[cerca];p=sh.points(a,d)
  v=.36*np.sin(.89*a+.57*d)+.43*np.sin(2.33*d-.49*a)+.46*np.cos(1.64*a+1.153*d)+.272*np.sin(2.68*d-1.42*a)
  n=.35*np.sin(.33*a+.147*d)+.37*np.cos(.17*a-.23*d)+.42*np.sin(.34*d-.18*a)
  suelo=cota(np.c_[a,d]);veto=(suelo<1.6)|sh.dwithin(huella('rail'),p,.24)|sh.dwithin(huella('pavement'),p,.09)
  peso=np.zeros(len(a));objetivo=st[cerca].copy()
  for tag,pol,ancho0,penumbra,rgb in zonas():
   dist=sh.distance(pol,p)
   z=dist-(v*.34+.21*n)*sat((dist-.15)*.64)
   q=sat((ancho0+penumbra-z)/penumbra)
   q=np.where(veto|(q<.068),0.,q)
   tinte=np.array(rgb)+v[:,None]*[4.,4.,3.]+n[:,None]*[5.,4.7,3.8]
   objetivo=np.where((q>=peso)[:,None],tinte,objetivo)
   peso=np.maximum(peso,q)
   tt=np.zeros_like(w,bool)
   tt[cerca]=(dist<(.08 if tag.startswith('K0')else ancho0*.6))&~veto
   if tt.any():mascaras[tag]=tt
   test|=tt
  target=peso[:,None]
  st[cerca]+=(objetivo-st[cerca])*target*.88
  masc[cerca]*=1.-target
  w[cerca]=np.where(peso>.0,np.rint(11*peso)+1,0).astype('B')
  bc=test.reshape(128,4,128,4).any((1,3)).repeat(4,0).repeat(4,1)
  t=w[cerca];t[bc[cerca]&(t==0)&~veto]=1;w[cerca]=t
  assert not w[cerca][veto].any()
  if test.any():assert np.min(w[test])>=10
 return np.uint8(np.rint(masc).clip(0,255)),np.uint8(np.rint(st).clip(0,255)),w,x,y,test,mascaras
def preparar(dst):
 anterior.inputs=origen
 anterior.pintar=pintar
 sal={};meta={}
 for i,j in [(9,13),(9,14),(10,13),(10,14)]:
  data,info=anterior.componer(i,j)
  sal.update(data);meta.update(info)
 dis.ctx['paa']=origen
 n=dis.ctx['contrastar'](sal)
 assert n==240 and len(sal)>=2 and len(sal)<=8
 for name,(u,_)in sal.items():put(dst/'capas'/name,u)
 assert all(o['exterior']==0 for o in meta.values())
 save(dst/'capas.json',dict(antes=ID0,union=n,capas=meta))
 print('Capas',len(meta),'solapes',n,flush=True)
if __name__=='__main__':preparar(T/sys.argv[1])
