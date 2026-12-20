from territorio import *
from geometria import raster
from scipy import ndimage as ndi
def mascara(t,extra=0.,size=6,dim=2048):
 # Huella conservadora de todos los triángulos, entre vértices que podrían intervenir.
 m=np.zeros((dim+1,dim+1),np.int32)
 for first in range(0,len(t),150000):
  q=t[first:first+150000,:,::2]/[size,-size]+[0,dim-1]
  l,u=np.clip(np.floor(q.min(1)-extra/size).astype(int),0,dim-1),np.clip(np.ceil(q.max(1)+extra/size).astype(int)+1,0,dim)
  for a,b,w in [(l,l,1),(u,u,1),(l,u,-1),(u,l,-1)]:np.add.at(m,(a[:,1],b[:,0]),w)
 return m.cumsum(0,dtype=np.int32).cumsum(1,dtype=np.int32)[:-1,:-1]>0
def malla(t):
 # Ráster de búsqueda para situar las orillas. La medición final usa los triángulos completos.
 a=raster(t,6144.,6138.,2,6145)[::3,::3]
 return a[:2048,:2048].copy()
def escarpes(g):
 x,z=np.gradient(g.astype(float))
 diag=(np.roll(g,(-1,-1),(0,1))+np.roll(g,(1,1),(0,1))-2*g)/2.
 gxx=ndi.convolve1d(g,[1,-2,1],axis=1);gzz=ndi.convolve1d(g,[1,-2,1],axis=0)
 return np.maximum.reduce((abs(gxx),abs(gzz),abs(diag))),np.hypot(x,z)
def prepara():
 a={k:capa(k) for k in ('vista','agua','grava','gravaV','rail','firme')}
 for k,v in a.items():
  print(k,len(v),len(np.unique(capa(k+'id'))),np.round(np.percentile(np.max(np.ptp(v[:,:,::2],axis=1),axis=1),[50,95,100]),1))
 agua=mascara(a['vista'])|mascara(a['agua'])
 grava=mascara(a['grava'])|mascara(a['gravaV'])
 vias=mascara(a['rail'],1.2)|mascara(a['firme'],1.2)
 ap=np.zeros_like(agua)
 x,z=np.meshgrid(np.arange(2048)*6,12282-np.arange(2048)*6)
 for i in pool:
  n=model(i)
  if not n.startswith('dz/structures'):continue
  px,pz=pose(i)[3,::2];d=7 if 'stones' in n else 11 if 'concrete' in n else 34 if '50' in n else 29 if '40' in n else 20
  rows=slice(max(0,(2047-int(pz/6))-8),2047-int(pz/6)+9);cols=slice(max(0,int(px/6)-8),int(px/6)+9)
  ap[rows,cols]|=(x[rows,cols]-px)**2+(z[rows,cols]-pz)**2<d*d
 reserva=np.logical_or.reduce(list(M.values())+[vias,ap])
 lejos=eTree.query(np.c_[x.ravel(),z.ravel()],distance_upper_bound=53)[0].reshape(x.shape)>52
 ip=np.where(~lejos);lejos[ip]=fuera(np.c_[x[ip],z[ip]],48)
 costa=ndi.distance_transform_edt(~(agua|grava))*6
 cerca=(costa<44.)&lejos
 print('huellas',[(n,int(t.sum()))for n,t in zip(['agua','grava','via','apoyo','reserva','fuera','cerca'],[agua,grava,vias,ap,reserva,lejos,cerca])])
 np.savez_compressed(a0/'lim.npz',agua=agua,grava=grava,vias=vias,ap=ap,reserva=reserva,lejos=lejos,costa=costa)
 cur,s=escarpes(G0);m=cerca&~reserva
 for k in [cur,s]:
  print(np.round(np.percentile(k[m],[50,80,95,99,99.9,100]),2))
  r,c=np.where(m&(k==ndi.maximum_filter(k*m,size=17)))
  q=np.argsort(-k[r,c])[:19]
  print(np.stack([x[r,c],z[r,c],G0[r,c],cur[r,c],s[r,c],costa[r,c]],axis=-1)[q].round(2))
if __name__=='__main__':prepara()
