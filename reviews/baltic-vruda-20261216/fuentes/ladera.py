from estudio_salida import *
from scipy.spatial import cKDTree
import tejer,_winapi
from functools import cached_property
# Repliegue de la única junta seca casi recta. Metros por fila y columna del modelo,
# siguiendo la curva de nivel desde la boca de la poza hacia la copa del abeto.
I=D/'I'
SPEC=19394389
def triangles_index(l,test):
 return np.array([[v.point_index for v in f.vertices]for f in l.faces if test(f.texture)])
def medidas(grid):
 x,z=grid[:,:,0],grid[:,:,2]
 return grid[:,:,1]-alturas(x,z)
def orillo(grid):
 # En el lado seco de la fila 29, sin tocar la junta 0 ni la cresta de la 36.
 d=np.zeros(grid.shape[:2])
 d[1:5,30:36]=[[.06248,.15992,.17734,.11821,.10610,.04138],
                [.13457,.22344,.24668,.16847,.15457,.08965],
                [.10572,.13591,.09459,.05145,.04902,.02794],
                [.04033,.05007,.02885,.00874,.00449,.00202]]
 return d
def tessellate(l,p,f):
 a=triangles_index(l,f)
 return (pts(l)+p)[a]
class Frente:
 def __init__(self):
  i=SPEC;self.name=Path(model(i)).name
  path=I/'project/tramos'/self.name
  self.b=path.read_bytes()
  self.m=msource(i);h,g,me,rd=self.m.lods;self.p=pos(i)
  assert emit(self.m)==self.b
  t=pts(rd)[:819];self.grid=(t+self.p).reshape(21,39,3)
  assert np.array_equal(pts(h)[:819],t)
  self.idx=triangles_index(rd,lambda s:'gravel'in s)
  assert np.array_equal(self.idx,triangles_index(h,grava))
  gg=pts(g).reshape(-1,6,3)
  assert np.max(abs(gg[:,:3]-t[self.idx]))<.000002 and np.max(abs(gg[:,3:]-gg[:,:3]+[0,.36,0]))<.000002
  self.d=orillo(self.grid)
  self.pret=self.grid.reshape(-1,3)[self.idx]
  self.post=self.grid.copy();self.post[:,:,1]-=self.d
  self.post=self.post.reshape(-1,3)[self.idx]
  self.touch=(self.d.ravel()[self.idx]>0).any(1)
  self.wetids=sorted(set(colindantes('VR2')[2]+sectors['VR2']))
 def olas(self,road):
  T=[];W=[]
  for i in self.wetids:
   if not road:b,w=getgeo(i)
   else:
    o=odol(i)
    l=o.lods[-1];assert any('water_ext' in s for s in l.textures), (i,l.textures)
    b=triangles(i,l,lambda s:'gravel' in s)
    w=triangles(i,l,lambda s:'water_ext' in s)
   if i!=SPEC:T.append(b)
   W.append(w)
  return np.vstack(T),np.vstack(W)
 def barrido(self,step=.015,n=801,pair=None):
  # Tanto cara visible como apoyo compilado sobre el mismo suelo de 6 m.
  ctr=[5211.8,5887.1];xx,zz=ctr
  a=self.pret if pair is None else pair[0];b=self.post if pair is None else pair[1]
  assert np.all(abs(self.pret[self.touch][:,:,::2]-ctr)<step*(n-1)/2-.02)
  t=step*(np.arange(n)-(n-1)*.5)
  X,Z=np.meshgrid(xx+t,zz-t);landY=alturas(X,Z)
  def scan(t):return raster(t,xx,zz,step,n)
  g0=scan(a);g1=scan(b)
  out={}
  for road in [False,True]:
   T,W=self.olas(road)
   f=np.maximum(landY,scan(T));w=scan(W)
   aa=np.maximum(f,g0);bb=np.maximum(f,g1)
   dif=aa-bb;delta=abs(dif)>.00001
   assert dif.min()>-.000008 and delta.any() and dif.max()<.35
   wet=(w>aa);wet2=(w>bb)
   conflict=(wet!=wet2)|((np.abs(dif)>.000008)&wet)
   if conflict.any():
    print('conflicto',road,wet.sum(),conflict.sum(),int((wet!=wet2).sum()),[(round(u[conflict].min(),4),round(u[conflict].max(),4))for u in [X,Z,w,aa,bb,dif]])
   assert wet.any() and not conflict.any()
   dist=ndi.distance_transform_edt(~wet)*step
   margin=(bb-w)[delta]
   dx=delta&(w>-80)
   dp=np.hypot(X-5215.99,Z-5886.98)
   assert dp[delta].min()>1.4
   dl=ndi.distance_transform_edt(~wet)*step
   slope=lambda u:np.hypot(*np.gradient(u,step))
   sl0=slope(aa);sl1=slope(bb)
   field=ndi.binary_dilation(delta,iterations=2)
   val=lambda s:float(np.round(s,5))
   getmax=lambda m:float(np.max(m[field]))
   def stats(s):return [val(q)for q in np.quantile(s[field],[.50,.90,.99,1])]
   def asmo(s):
    # Flexión de normales en un entorno de media zancada.
    gy,gx=np.gradient(ndi.gaussian_filter(s,.087/step),step)
    n=np.stack([gx,gy,np.ones_like(gx)])
    n=n/np.linalg.norm(n,axis=0)
    off=round(.25/step)
    return np.maximum(*[np.rad2deg(np.arccos(np.clip(np.sum(np.roll(n,off,axis=j)*np.roll(n,-off,axis=j),axis=0),-1,1)))for j in [1,2]])
   def same(s):return int(np.sum((s>=f)&(s<=f+.014)&(s>0.)&field))
   out['contacto'if road else 'visible']=dict(paso=step,puntos=int(delta.sum()),area_m2=val(delta.sum()*step**2),min_margen_m=val(margin.min())if dx.any()else None,muestras_con_lamina_bajo_talud=int(dx.sum()),cambios_humedos=int(np.sum(wet!=wet2)),margen_hasta_agua_m=val(dl[delta].min()),area_mojada_m2=val(wet.sum()*step**2),min_dist_abeto_m=val(dp[delta].min()),max_repliegue_visible_m=val(dif.max()),rasante_antes=stats(sl0),rasante_despues=stats(sl1),flexion_antes=stats(asmo(aa)),flexion_despues=stats(asmo(bb)),area_apenas_superpuesta_m2=[val(same(s)*step**2)for s in (g0,g1)],caja=[[val(u[delta].min()),val(u[delta].max())] for u in (X,bb,Z)])
  return out
 def contorno(self,a,b):
  t0=self.grid[0,29,::2];e=(self.grid[5,29,::2]-t0)/5;u=(self.grid[0,34,::2]-t0)/5
  def localinfo(tris):
   q=tris.copy()
   q[:,:,::2]=(q[:,:,::2]-t0)@np.linalg.inv(np.array([e,u]))
   t=raster(q,1.5,2.5,.01,751)
   r=np.arange(751)*.01-3.75
   X,Z=np.meshgrid(1.5+r,2.5-r)
   xz=t0+X[:,:,None]*e+Z[:,:,None]*u
   v=t-alturas(*xz.transpose(2,0,1))
   use=(Z[:,0]>=-.5)&(Z[:,0]<=5.9)
   left=np.argmax(v>0,1)
   assert left[use].min()>1
   changes=np.sum((v[:,:-1]>0)!=(v[:,1:]>0),1)
   return X[0,left[use]],Z[use,0]+29,changes[use]
  before,fr,c1=localinfo(a);after,_,c2=localinfo(b)
  rows=[[round(float(f),2),round(float(a),2),round(float(b),2),int(ct)]for f,a,b,ct in zip(fr[::-20],before[::-20],after[::-20],c2[::-20])]
  use=(fr>=29)&(fr<=34)
  def geom(r):
   x=r[use];x1=np.polyfit(fr[use],x,1);y=np.polyval(x1,fr[use])
   return dict(excursion_m=round(float(x.max()-x.min()),3),separacion_rms_recta_m=round(float(np.square(x-y).mean()**.5),4),saltos_m=round(float(abs(np.diff(x)).max()),3))
  assert np.max(c2[use])==1 and np.min(c2[use])==1
  return dict(antes=geom(before),despues=geom(after),perfil=rows)
if __name__=='__main__':
 f=Frente()
 print('moved', (f.d>0).sum(), f.touch.sum(), f.d.max())
 print(f.contorno(f.pret,f.post))
 print(f.barrido())
