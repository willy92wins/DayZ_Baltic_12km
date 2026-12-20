"""Capa transitable común. Alturas de proyecto, curvas de acuerdo y triangulación indexada."""
from trazado import *
import scipy.spatial as sp
from scipy import ndimage as filtros
from paso import RUTA_PIE
# Atlas único. Las cuatro reservas se corresponden con la planta desplegada.
RECORTES={
 'lonja':sh.box(-17.50,-24.34,22,-5.84),
 'calle':sh.box(-37,-28,-17.50,16),
 'fondo':sh.box(-17.50,6.10,22,10),
 'costado':sh.box(18,-5.84,22,6.10)}
PARTES={'plazoleta':('lonja','costado','fondo'),'acceso':('calle',)}
CENTROS={'plazoleta':np.array([.88,-8.16,0.]),'acceso':np.array([-24.9,-6.1,0.])}
NUEVOS={k:('baltic_m01_'+k) for k in PARTES}
ESC=106
def papelUV(k,x,y):
 if k=='lonja':return 30+(x+17.5)*ESC,20+(-y-5.84)*ESC
 if k=='calle':return 66+(12.1-y)*ESC,2080+(-17.5-x)*ESC
 if k=='fondo':return 30+(x+17.5)*ESC,3848+(8-y)*ESC
 if k=='costado':return 2450+(y+6.1)*ESC,1460+(x-18.35)*ESC
 raise KeyError(k)
def papelXY(k,u,v):
 if k=='lonja':return (u-30)/ESC-17.5,-(v-20)/ESC-5.84
 if k=='calle':return -(v-2080)/ESC-17.5,12.1-(u-66)/ESC
 if k=='fondo':return (u-30)/ESC-17.5,8-(v-3848)/ESC
 if k=='costado':return (v-1460)/ESC+18.35,(u-2450)/ESC-6.1
 raise KeyError(k)
def satura(x,lo=0.,hi=1.):
 a=np.clip((x-lo)/(hi-lo),0.,1.)
 return a*a*(3.-2*a)
@lru_cache(1)
def extendida():
 x,y=np.meshgrid(np.arange(-39,26,.1),np.arange(-30,20,.1))
 a=rasante(np.stack((x,y),axis=2))
 return filtros.gaussian_filter(a,7,mode='nearest')
def altura(xy):
 ins=A(xy,dtype=float).reshape(-1,2)
 x,y=ins.T
 g=planta()
 # Suavizar las diagonales del DTM de seis metros con un núcleo de 70 cm.
 h=rasante(ins)
 z=filtros.map_coordinates(extendida(),[(y+30)*10,(x+39)*10],order=1,mode='nearest')
 z=np.clip(z,h-.016,h+.015)
 acera=g['subida']
 # Espesor entre 2 y 5 cm. Aliviaderos y bombeo longitudinal sin ruido de alta frecuencia.
 esp=.028+.015*satura(x,-16,-7)+.004*np.sin(.7*x+.11*y)*np.cos(y*.6)
 z+=esp+.0023*np.sin(.37*y-.86*x)
 def fundir(q,peso):
  nonlocal z
  z=z+(q-z)*peso
 # Limitación superior coordinada con las dos losas inclinadas existentes.
 fundir(.0335+.001*np.cos(x),satura(y,-9.6,-7.95)*satura(abs(x),10.40,8.75)*satura(y,-4,-6))
 fundir(.023,satura(x,-21.6,-19.58)*satura(y,2.4,3.2)*satura(y,7.26,6.38))
 # Tramo entre el rebaje de acera diagonal y la calzada. Continuidad en los dos extremos.
 ar=acera[0,:2];ve=acera[1,:2]-ar;ve=ve/np.linalg.norm(ve)
 f0=ins-ar
 t=np.clip(f0@ve,0,np.linalg.norm(acera[1,:2]-ar))
 d=np.linalg.norm(f0-t[:,None]*ve,axis=1)
 fundir(acera[0,2]-.001,satura(d,1.52,.04))
 # Entregas a ras de las dos calles existentes. La tela de camino de DayZ descansa sobre el DTM.
 norte=(y-8.756)*.413-(x+21.86)*.911
 fundir(h+.0015,satura(norte,.17,1.38)*satura(y,3.8,5.75)*satura(x,-18.95,-20.3))
 sur=np.maximum.reduce([(-y-24.01)+.515*(x+17.42),(-y-24.01)-.34*(x+17.42)])
 fundir(h+.0015,satura(sur,-1.76,-.28)*satura(x,-22.21,-21.03)*satura(x,-8.,-9.14)*satura(y,-14.5,-17.6))
 fundir(h+.003,satura(-x,30.23,31.41)*satura(-y,13.43,15.2))
 # Recibir la pieza real del andén. No extrapolar por fuera del espaldón de la madera.
 r=g['plataforma']
 yp=np.interp(x,r[:,0],r[:,1])
 zp=np.interp(x,r[:,0],r[:,2])
 fundir(zp-.003+.028*(y-yp),satura(y-yp,1.54,.005)*satura(x,-8.,-6.13))
 # El tapajuntas metálico enlaza la última losa con los tres apoyos de madera.
 z+=np.maximum(0,h+.016-z)*satura(y,-22.6,-23.9)*satura(x,-7.65,-6.10)
 return z.reshape(np.shape(xy)[:-1])
def cota(x,y):return float(altura([x,y]))
def malla_poligono(p,k,sep):
 # Bordes comunes muestreados con el mismo paso. Recuperar aristas cóncavas
 # subdividiéndolas antes de eliminar los triángulos exteriores.
 rings=[]
 for ring in [p.exterior,*p.interiors]:
  ab=sh.get_coordinates(ring)
  r=[]
  for a,b in pairwise(ab):
   d=np.linalg.norm(a-b)
   if d<.0009:continue
   lim=.51 if abs(a[0]+17.5)<.004 and abs(b[0]+17.5)<.004 else min(.66,sep*.90)
   if min(a[1],b[1])<-22 and min(a[0],b[0])>-6.7:lim=.193
   if abs(a[0]+19.42)<.01 and abs(b[0]+19.42)<.01:lim=.45
   if d<.055 and len(r):continue
   r.extend(np.linspace(a,b,max(1,math.ceil(d/lim)),endpoint=False))
  rings.append(np.round(r,5))
 pp=sh.Polygon(rings[0],rings[1:])
 assert pp.is_valid,(k,sh.is_valid_reason(pp))
 x,y,X,Y=pp.bounds
 i,j=np.meshgrid(np.arange(x+sep*.16,X,sep),np.arange(y+sep*.08,Y,sep*.87))
 a=np.column_stack(((i+(np.arange(i.shape[0])%2)[:,None]*.5*sep).ravel(),j.ravel()))
 # Afino en la bajada de la rampa y en los cambios de pendiente en el radio del giro.
 if k=='lonja' and sep<1.:
  xi,yi=np.meshgrid(np.arange(-5.65,-2.14,.294),np.arange(-24.71,-22.63,.26))
  a=a[(a[:,1]>-22.24)|(a[:,0]<-6.9)]
  a=np.vstack([a,np.column_stack([xi.ravel(),yi.ravel()])])
 a=a[sh.contains_xy(pp,a[:,0],a[:,1])]
 if len(a):
  d=sh.distance(pp.boundary,sh.points(a))
  a=a[d>np.where((a[:,1]<-22.37)&(a[:,0]>-6.9),.145,min(.43,sep*.53))]
 for intento in range(10):
  edges=set();n=0
  for r in rings:
   edges.update((i,i+1) for i in range(n,n+len(r)-1))
   edges.add((n,n+len(r)-1));n+=len(r)
  v=np.vstack(rings+[a])
  nd=sp.Delaunay(v)
  f=nd.simplices
  ee=np.sort(np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1)
  missing=edges.difference(map(tuple,ee))
  if not missing:break
  j=0;rs=[]
  for r in rings:
   rr=[]
   for ix in range(len(r)):
    q=r[ix];p2=r[(ix+1)%len(r)]
    rr.append(q)
    if tuple(sorted((j+ix,j+(ix+1)%len(r)))) in missing:rr.append((q+p2)/2)
   j+=len(r);rs.append(np.asarray(rr))
  rings=rs
 else:raise ValueError((k,len(missing)))
 mid=v[f].mean(1)
 f=f[sh.contains_xy(pp,mid[:,0],mid[:,1])]
 z=altura(v)
 pts=np.column_stack((v,z))
 a0=pts[f[:,1]]-pts[f[:,0]];a1=pts[f[:,2]]-pts[f[:,0]]
 nn=np.cross(a0,a1)
 assert nn[:,2].min()>1e-6 and abs(.5*nn[:,2].sum()-pp.area)<1.e-5,(k,nn[:,2].min(),.5*nn[:,2].sum(),pp.area)
 bds=[np.array(e) for e in sorted(edges)]
 return pts,f,bds,pp
@lru_cache(16)
def panel(k,detalle=1):
 p=planta()['losa'].intersection(RECORTES[k])
 assert p.geom_type=='Polygon',(k,p.geom_type)
 return malla_poligono(p,k,{1:.76,2:1.26,3:1.84,4:2.41}[detalle])
def comprobar():
 for clave in RECORTES:
  pts,f,bds,g=panel(clave)
  tri=pts[f]
  nn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
  gr=np.linalg.norm(nn[:,:2],axis=1)/nn[:,2]
  qa=tri.mean(axis=1)
  d=qa[:,2]-rasante(qa[:,:2])
  uv=np.array(papelUV(clave,*pts[:,:2].T)).T
  print(clave,len(f),len(bds),'u/v',np.round([uv.min(0),uv.max(0)]),'pend%',np.round(np.percentile(gr,[95,100])*100,2),'libre mm',np.round(np.percentile(d,[0,50,100])*1000,1),'máx',np.round(qa[gr.argmax()],2),flush=True)
  for i in (2,3,4):panel(clave,i)
 for k in ('lonja','calle'):
  a=panel(k)[0];print('costura',k,a[np.abs(a[:,0]+17.5)<1e-4][:3].round(4))
if __name__=='__main__':comprobar()
