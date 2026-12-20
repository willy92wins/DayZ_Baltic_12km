from tTaller import *
import sMaterial as sm
import mezcla51 as m
from PIL import Image
N=m.N
A0=read(S/'mezcla.json')
campos={'ZT':['ZS','ZT'],'ZB':['ZP'],'SABA':['SB'],'KUREYA':['K','KR'],'TI':['TI','TN'],'TOS1':['TO'],'COMUNA':['COMUNA']}
@lru_cache(None)
def r0():
 p=S/'pesos/riberas51_mask.png'
 assert sha(p)==A0['producto']
 return np.asarray(Image.open(p).convert('RGB'))
def landT(X,Z):
 i=int(np.mean(X)//384);j=int((12288-np.mean(Z))//384)
 name=capaL(i,j);p=T/'project'/name
 b=p.read_bytes()if p.exists()else data(name)
 grid=np.stack([12288-Z-384*j+63.5,X-384*i+63.5])
 assert grid.min()>=0 and grid.max()<=511
 a=textura(b)
 return name,code(b),np.array([ndi.map_coordinates(a[:,:,k].astype(float)/255.,grid,order=1) for k in range(3)])
def campoT(k):
 z1,z2=m.tilepos(k)
 mk=r0()[z2:z2+N,z1:z1+N]
 if k not in campos:return mk,matsS[k]
 x,z,L=s.mes(k)
 u=(np.arange(N)+.5-N*.5)*(L/N)
 X,Z=np.meshgrid(x+u,z-u)
 if k!='COMUNA':
  rgb,rec=sm.campo(k)
 else:
  rgb,rec=editaN.tarmac(k)
  assert np.max(abs(np.array(rec['centro'])-[x,z]))<1.e-5
 t=rgb.astype(float)/255.
 target=np.zeros_like(t);wing=X*0.;covered=X*0.
 # Saturar menos la grava de la capa alta. La transición llega hasta el límite real
 # del parche, incluso si por el solape queda fuera del contorno del agua.
 for focus in campos[k]:
  d=terreno(focus)
  a,b,rx,rz=sitios[focus]
  dist=np.hypot((X-a)/rx,(Z-b)/rz)
  mask=dist<1.102
  xx=X[mask];zz=Z[mask]
  sample=lambda g:eval2(d,g,xx,zz)
  edge=(edt(d['piezas']>d['t']-.001)-edt(d['piezas']<=d['t']-.001))*d['step']
  band=sample(edge)
  high=sample(d['techo']-d['t'])
  water=sample(d['humedo'])
  dry=fade((water-.051)/.641)
  if k=='COMUNA':dry*=fade((sample(d['d'])-.197)/.76)
  waves=.39*np.sin(xx*1.6-.42*zz)+.38*np.cos(.85*zz-1.153*xx)+.22*np.sin(2.17*zz+.61*xx)
  taper=1.-fade((dist[mask]-.698)/.388)
  source=rgb[mask].astype(float)/255.
  bridge=(1.-fade((band-.148-.154*waves)/1.07))
  bridge=np.maximum(bridge,1.-fade((high-.017)/.218))
  outer=dry*(.327+.646*bridge)
  name,h,weights=landT(X,Z)
  a0,a1,a2=weights[:,mask]
  tol=.112 if k!='COMUNA'else .067
  sand=.064+tol*(1.-bridge)+.048*waves
  wood=.032+.315*a0+.053*(1.-bridge)-.025*waves
  grass=.044+.423*np.minimum(a1+a2,1.)+.084*(1.-bridge)+.056*waves
  dest=np.clip(np.stack([sand,wood,grass],axis=1),0.,1.)
  if k=='COMUNA':dest[:,0]*=.43
  new=source+outer[:,None]*(dest-source)
  bigger=taper>covered[mask]
  target[mask]=np.where(bigger[:,None],new,target[mask])
  covered[mask]=np.maximum(taper,covered[mask])
  wing[mask]=np.maximum(taper*outer,wing[mask])
 result=mk.astype(float)*(1.-covered[:,:,None])+255.*target*covered[:,:,None]
 assert np.allclose(mk[covered==0.],result[covered==0.])
 rec.update(sectores_T=campos[k],transicion_m2=round(float((wing>.12).sum()*(L/N)**2),2),junta_T=np.round((result[wing>.52]/255.).mean(0),4).tolist()if (wing>.52).any()else None)
 return np.rint(result).astype('u1'),rec
def build():
 cambios()
 materiales()
 for n in ('mundo.json','baltic_trial.wrp'):
  enlace(S/n,T/n)
 sets={n:v['id']for n,v in matsS.items()}
 m.sectors=m.grupos=sm.sectors=sets
 m.meseta=s.mes;m.nueva=proyecto;m.extra=lambda x,z,L:cerca(x,z,.51*L+.6)
 m.land=editaN.land=landT
 sm.changes=set(campos)
 sm.cercanas=m.extra
 assert all(list(m.tilepos(k))==v['esquina']for k,v in matsS.items())
 m.field=campoT
 if not(T/'mezcla.json').exists():m.write_assets(T)
 q=read(T/'mezcla.json')
 assert q['mundo']==sha(T/'baltic_trial.wrp')==A0['mundo']
 assert q['rvmat']==A0['rvmat']and q['mascara']!=A0['mascara']
 assert all(q['regiones'][k]['id']==v for k,v in sets.items())
 assert all(q['regiones'][k]==matsS[k]for k in sets if k not in campos)
 stats=read(S/'orlasS.json')
 stats['sectores_T']=list(campos);stats['base']=A0['mascara']
 save(T/'orlasT.json',stats)
if __name__=='__main__':build()
