from taller51 import *
import obra51,mezcla51,contrastar51,taller51
import arcenesN
from scipy.spatial import cKDTree
salida=D/'N'
orillas={'GIRO','ZHEL','SUYDA','SABA','TOS2','VRUDA','HORM'}
claras=orillas|{'T101','LY1','LY3'}
manto=claras|{'TIGB'}
capaN=marca+'_ribera.rvmat'
nuevas=arcenesN.sholders
ext={i:k for k,ls in nuevas.items()for i in ls}
orden={**familias,**ext}
idsN=[i for i in orden if orden[i]in manto or i in ext]
ante=read(D/'M/mezcla.json')['regiones']
basepatch=obra51.overlay
@lru_cache(None)
def terrenoN(i):
 p=D/'Napa'/f'{i}.npy'
 dest=D/'Nfino'/p.name
 if dest.exists():
  meta=read(dest.with_suffix('.json'))
  assert meta['origen']==sha(p) and meta['destino']==sha(dest)
  p=dest
 a=basepatch(i)
 if i==16822583:return np.load(D/'tosv1.npy')
 if not p.exists():return a
 return np.vstack((a,np.load(p)))
@lru_cache(None)
def taludes(i):
 return triangles(i,odol(i).lods[0],grava)
@lru_cache(None)
def marcoN(k):
 if k in nuevas:
  g=np.vstack([q for i in nuevas[k]for q in (taludes(i),terrenoN(i)) if len(q)])
  lo=g[:,:,::2].min((0,1));hi=g[:,:,::2].max((0,1))
  x,z=(lo+hi)*.5
  return float(x),float(z),float(np.ceil(np.max(hi-lo)*1.10+6.))
 a=ante[k]
 if k in orillas and k!='GIRO':
  t=np.vstack([nueva(i)[0]for i in grupos[k]if len(nueva(i)[0])]).reshape(-1,3)
  side=2.*float(np.max(np.abs(t[:,::2]-a['centro'])))
  if side>.942*a['lado']:return *a['centro'],float(np.ceil(side*1.058+2.))
 return *a['centro'],a['lado']
def fijar():
 aplicar()
 obra51.m25=lambda i:D/'N25'/f'{i}.npz'
 for mod in (obra51,mezcla51,taller51,contrastar51):
  mod.overlay=terrenoN
  mod.meseta=marcoN
 mezcla51.sectors={**grupos,**nuevas}
 taller51.familias=orden
 nueva.cache_clear()
def tarmac(k):
 x,z,L=marcoN(k)
 n=N;st=L/n
 u=np.arange(n)*st+.5*st-L/2
 X,Z=np.meshgrid(x+u,z-u)
 name,h,m=land(X,Z);soil,grass,tall=m
 sol=np.vstack([triangles(i,odol(i).lods[-1],lambda t:'asphalt'in t)for i in nuevas[k]])
 via=raster(sol,x,z,st,n)>0
 geom=np.vstack([q for i in nuevas[k]for q in (taludes(i),terrenoN(i)) if len(q)])
 height=raster(geom,x,z,st,n)
 F=alturas(X,Z)
 actual=height>F-.002
 dry=actual&~via
 assert dry.any()and via.any()
 # Teselas en coordenadas mundiales para casar las dos piezas a ambos lados de cada unión.
 a=.41*np.sin(.93*X+.83*Z)+.37*np.cos(.85*Z+.64*X)+.22*np.sin(1.94*X-3.63*Z)
 b=.46*np.sin(1.85*X-1.42*Z)+.28*np.cos(.73*Z-1.22*X)+.26*np.sin(4.69*Z-4.1*X)
 c=.48*np.cos(.71*X+.29*Z)+.31*np.sin(.68*Z-.27*X)+.21*np.cos(1.65*Z+1.12*X)
 dist=ndi.gaussian_filter(edt(~via)*st,.142/st)
 coverage=1.-fade((dist-.21-.28*a-.26*c)/1.86)
 outer=1.-fade((height-F-.036)/.29)
 outer=np.maximum(outer,1.-fade((st*edt(actual)-.007)/.56))*fade((dist-.20)/.63)
 r0=coverage*(.62+.094*b+.05*a)+.035
 g0=(1.-coverage)*(.28+.33*soil+.11*c+.064*a)+.036
 b0=(1.-coverage)*(.21+.46*np.minimum(1,grass+tall)+.17*b-.057*a)+.014
 rgb=np.stack([r0*(1.-outer),g0*(1.-outer)+outer*(.926*soil+.021),b0*(1.-outer)+outer*(.91*np.clip(grass+tall,0.,1.)+.022)],axis=-1)
 rgb=ndi.gaussian_filter(np.maximum(0,rgb),(.93,.93,0.))
 rgb/=np.maximum(1.,np.sum(rgb,axis=-1,keepdims=True))
 def mix(who):return np.round(rgb[who].mean(0),4).tolist()if who.any()else None
 rim=dry&(outer>.55)
 meta=dict(id=nuevas[k],centro=[x,z],lado=L,paso=st,esquina=list(tilepos(k)),capa=name,sha_capa=h,vecinos=nuevas[k],seca_m2=round(float(dry.sum()*st*st),2),junta=mix(rim),ribera=mix(dry&(dist<.62)),sumergido=None,n_junta=int(rim.sum()))
 return np.rint(rgb*255).astype('u1'),meta
@lru_cache(1)
def old():
 path=D/'K2/pesos/riberas51_mask.png'
 assert sha(path)==read(D/'M/mezcla.json')['producto']
 return np.asarray(Image.open(path).convert('RGB'))
antescampo=mezcla51.field
def nuevo(k):
 if k in nuevas:return tarmac(k)
 if k in manto:return antescampo(k)
 x,z=tilepos(k)
 return old()[z:z+N,x:x+N],ante[k]
def preparar():
 fijar()
 for k in manto:
  t=np.vstack([nueva(i)[0]for i in grupos[k]if len(nueva(i)[0])]).reshape(-1,3)
  uv1(k,t[:,::2])
 for k in nuevas:print(k,marcoN(k),flush=True)
 mezcla51.field=nuevo
 if not (salida/'mezcla.json').exists():mezcla51.write_assets(salida)
 f=salida/'project'/mezcla51.mat
 capa0=f.read_bytes()
 assert capa0.count(b'0.704,0.772,0.686,1')==2
 rv=put(salida/'project'/capaN,capa0.replace(b'0.704,0.772,0.686,1',b'0.937,0.971,0.916,1'))
 q=read(salida/'mezcla.json')
 save(salida/'orlas.json',dict(ligera=sha(rv),archivo=capaN,principal=q['rvmat'],teselas=len(q['regiones']),sectores=sorted(claras),material_nuevo=sorted(set(nuevas)|manto),geometria=sorted(set(nuevas)|orillas),modelos=idsN))
if __name__=='__main__':preparar()
