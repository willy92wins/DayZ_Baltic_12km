"""Soleras independientes con borde de entrega bajo. La huella del neumático nunca es un Roadway."""
from pavimentos import *
from scipy.spatial import Delaunay
CAMBIO=(-27.1,-31.25,10.7,-12.33)
@lru_cache(None)
def trazado_camion():
 return convertir('U02',sh.LineString(LOTES['U02']['giro_camion']['linea']))
@lru_cache(None)
def barro():
 # Delimitar la mancha a lo largo de la curva. Sin plano sobre la zona ni sobre las pilas de leña.
 c=trazado_camion()
 cub=sh.box(*CAMBIO).buffer(-.06)
 p=(c.buffer(3.38,quad_segs=5).intersection(cub)).simplify(.09)
 p=p.difference(sh.box(-20.78,-31.5,-8.1,-26.4)).simplify(.055)
 assert p.is_valid and p.geom_type=='Polygon'
 return p
def carril(p):
 a,b,c,d=CAMBIO;u,v=np.moveaxis(np.asarray(p),-1,0)
 return np.stack([(u-a)/(c-a),(d-v)/(d-b)],-1)
def nivel(k,p,geo,tierra=False):
 z=altura(k,p)
 if tierra:return z+.013
 d=sh.distance(geo.boundary,sh.points(p))
 # Bajar durante los últimos 60 cm. La lámina de sombra no sobrepasa el apoyo visible.
 return z+.014+.023*np.minimum(d/.65,1.)
def triangular(k,m,sep,tierra):
 assert m.is_valid and not m.interiors
 edges=[]
 for a,b in pairwise(sh.get_coordinates(m)):
  length=np.linalg.norm(a-b)
  if length<.004:continue
  edges.extend(np.linspace(a,b,math.ceil(length/max(.32,min(sep*.88,1.22))),endpoint=False))
 ring=np.round(edges,6);g=sh.Polygon(ring)
 assert g.is_valid and g.symmetric_difference(m).area<.003
 x,y,X,Y=g.bounds
 t,h=np.meshgrid(np.arange(x+sep*.185,X+sep,sep),np.arange(y+sep*.51,Y+sep,.87*sep))
 t[1::2]+=sep*.5
 p=np.stack([t,h],2)
 a=p[sh.contains_xy(g,t,h)]
 ad=sh.distance(g.boundary,sh.points(a))
 a=a[ad>min(sep*.43,.25)]
 # Recuperar cada arista de la región cóncava, evitando caras de geometría fuera de la pieza.
 for i in range(10):
  v=np.vstack((ring,a))
  f=Delaunay(v).simplices
  ee=np.sort(np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1)
  ids=np.arange(len(ring))
  bd=np.stack((ids,np.roll(ids,-1)),1)
  miss=set(map(tuple,np.sort(bd,axis=1))).difference(map(tuple,ee))
  if not miss:break
  vert=[]
  for j,l in bd:
   vert.append(ring[j])
   if (min(j,l),max(j,l)) in miss:vert.append((ring[j]+ring[l])*.5)
  ring=np.array(vert)
 else:raise ValueError((k,miss))
 co=v[f].mean(1)
 # Qhull también devuelve triángulos exteriores con tres puntos colineales. Excluir las caras de área nula en la frontera.
 im=sh.contains_xy(g,co[:,0],co[:,1]) & (sh.distance(g.boundary,sh.points(co))>2e-6)
 f=f[im]
 z=nivel(k,v,g,tierra)
 pts=np.column_stack([v,z])
 vec=np.cross(pts[f[:,1]]-pts[f[:,0]],pts[f[:,2]]-pts[f[:,0]])
 assert min(vec[:,2])>.000003 and abs(.5*vec[:,2].sum()-g.area)<.00001
 assert min(vec[:,2]/np.linalg.norm(vec,axis=1))>.78,(k,'normal',min(vec[:,2]/np.linalg.norm(vec,axis=1)))
 if sh.is_ccw(g.exterior):lado=bd
 else:lado=bd[:,::-1]
 return pts,f,lado,g
def medir(k,v,t):
 a=v[t]
 ab=np.vstack([a.mean(1),((a+np.roll(a,-1,axis=1))*.5).reshape(-1,3)])
 dz=ab[:,2]-altura(k,ab[:,:2])
 return [float(dz.min()),float(dz.max())]
def apoyo_exacto(k,v,t):
 # El DTM cambia de plano sobre X, Z y X+Z múltiplos de seis. Extremos en
 # vértices del firme, cruces con esas aristas y nodos de terreno interiores.
 p=red(k,v[:,:2]);wx=p[:,0];wz=p[:,1]
 a,b=np.unique(np.sort(np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]])),axis=1),axis=0).T
 inter=[v];suj=[np.repeat(np.arange(len(v))[:,None],3,1)]
 for u in (wx/6,wz/6,(wx+wz)/6):
  i,j=np.where(u[a]<=u[b],a,b),np.where(u[a]<=u[b],b,a)
  for n in range(1,1+int(np.max(np.ceil(u[j]-u[i])))):
   tr=np.floor(u[i])+n
   ids=tr<u[j]
   if ids.any():
    h,l=i[ids],j[ids]
    it=(tr[ids]-u[h])/(u[l]-u[h])
    inter.append(v[h]+(v[l]-v[h])*it[:,None])
    suj.append(np.stack([h,l,l],1))
 x,y=np.meshgrid(np.arange(math.ceil(wx.min()/6),wx.max()/6),np.arange(math.ceil(wz.min()/6),wz.max()/6))
 pt=dentro(k,np.c_[x.ravel(),y.ravel()]*6)
 tri=v[t];u=tri[:,1:,:2]-tri[:,0:1,:2]
 inv=np.linalg.inv(u.transpose(0,2,1))
 for f in pt:
  bc=np.einsum('ijk,ik->ij',inv,f-tri[:,0,:2])
  sel=np.where((bc.min(1)>=-1.e-7)&(bc.sum(1)<=1.0000001))[0]
  if len(sel):
   j=sel[0];po=tri[j,0]+bc[j]@(tri[j,1:]-tri[j,0])
   inter.append(po[None]);suj.append(t[j:j+1])
 arr=np.vstack(inter)
 return arr[:,2]-altura(k,arr[:,:2]),np.vstack(suj)
@lru_cache(None)
def placa(n,j):
 rod=n=='huella'
 k='U02'if rod else ZONAS[n][0]
 g=barro()if rod else trazas()[n]
 base=(.795,1.12,1.53,1.99)if rod else(.50,.75,1.12,1.59)
 if n=='sur':base=(.48,.62,.86,1.15)
 if n=='muelle':base=(.50,.75,1.12,1.55)
 a,f,b,p=triangular(k,g,base[j-1],rod)
 delta,s=apoyo_exacto(k,a,f)
 salto=np.zeros(len(a))
 np.maximum.at(salto,s.ravel(),np.repeat(.007-delta,3))
 assert salto.max()<( .013 if j==1 else .043),(n,j,salto.max())
 a[:,2]+=salto
 assert apoyo_exacto(k,a,f)[0].min()>.00699
 uv=carril(a[:,:2]) if rod else pix(n,a[:,:2])/4096.
 assert np.min(uv)>0 and np.max(uv)<1
 return a,f,b,p,uv
@lru_cache(None)
def soporte(k,n):
 a,f,b,p,uv=placa(n,1)
 verts=a[f]
 return verts, np.stack((verts[:,:,:2].min(1),verts[:,:,:2].max(1)),axis=1)
def vivo(k,x,y):
 for n,t in pav(k).items():
  if not sh.contains_xy(t,x,y):continue
  qq,b=soporte(k,n)
  tri=qq[(b[:,0,0]<=x)&(b[:,1,0]>=x)&(b[:,0,1]<=y)&(b[:,1,1]>=y)]
  z=tri[:,0];ab=tri[:,1:]-z[:,None,:]
  v=np.linalg.solve(ab[:,:,:2].transpose(0,2,1),([x,y]-z[:,:2])[:,:,None])[:,:,0]
  q=np.argmin(np.maximum(np.max(-v,axis=1),v.sum(1)-1))
  assert np.min(v[q])>-.0002 and v[q].sum()<1.001
  return float(z[q,2]+v[q]@ab[q,:,2])
 return float(altura(k,[x,y]))
if __name__=='__main__':
 from replanteo_local import lamina
 for k in IDS:
  extra={'huella':barro()} if k=='U02'else{}
  u=sh.union_all([firme(k)]+list(extra.values()))
  for j,r in vecinos(k).items():
   if r['tipo'] not in ('calle','agua'):assert not u.intersects(r['paso']),(k,j,sh.to_wkt(u.intersection(r['paso']).envelope,rounding_precision=1))
  for n,m in {**pav(k),**extra}.items():
   a,f,b,p,v=placa(n,1)
   print(n,round(m.area,2),np.round(medir(k,a,f),4),[len(placa(n,z)[1])for z in [1,2,3,4]])
  lamina(k,Z/'lugar'/(k+'a.png'),u)
