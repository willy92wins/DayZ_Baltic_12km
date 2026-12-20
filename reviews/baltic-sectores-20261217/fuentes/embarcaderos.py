from acceso_fino import *
from territorio_detalle import hidrografia
from lectura_corrientes import plano_agua
# Relacionar cada centro de costa con el agua real. No se crean muelles ni se cambia el WRP.
busca={'P01':(.75,69),'P06':(1.425,86),'P09':(.75,137),'P22':(2.65,128),'P26':(2.125,152),'L0091':(.75,119)}
class Lagunas:
 def __init__(self):
  root=D/'O1';self.root=root
  self.t=np.load(root/'altura_prueba.npy');assert code(self.t.tobytes())==read(root/'wrp.json')['alturas']
  self.sites={s['id']:s for s in read(root/'reparto5.json')if s['id']in busca}
  self.rail=mascara2()['tren']
  self.asfaltos=mascara2()
  wet=np.array(Image.open(gis/'worldcover_2021_3857.tif'))==90
  self.prot=rv|campo['apoyos']|wet
  self.rio=plano_agua('vista')[0]
  self.agua=hidrografia()
  self.copas=xz.astype(float)
  with np.load(root/'vegetacion.npz')as u:
   ix=u['planta'][u['traslado']];self.copas[ix]+=(u['nuevo'][u['traslado']].astype(float)-u['antes'][u['traslado']])[:,::2]
  self.lista=cKDTree(self.copas)
 def niveles(self,q):
  t=suelo(q,self.t);a=self.agua.top(q,.75);r=self.rio.top(q)
  return t,a,r
 def escena(self,k,paso=1.):
  s=self.sites[k];pos=np.array(s['p']);n,r=busca[k]
  u=np.arange(-r,r+.001,paso);L=len(u)
  p=np.stack(np.meshgrid(u,u),2).reshape(-1,2)+pos
  t,a,h=self.niveles(p)
  mar=(t<a)&(abs(a-n)<.002)&(h<a-.055)
  # Una orilla debe continuar en agua verdadera más allá de la primera línea de playa.
  costa=ndi.binary_dilation(mar.reshape(L,L)).ravel()&~mar&(t>=n-.005)&(t<n+.7)&(h<n-.12)
  d=leng(p-pos)
  id0=np.argmin(d)
  if costa.any():
   print(k,s['nombre'],s['agua'],t[id0].round(2),a[id0].round(2),'lago',n,'orilla',np.sum(costa),round(d[costa].min(),2),'fondo',np.sum(mar&(t<n-1.1)),flush=True)
  else:print(k,s['nombre'],s['agua'],t[id0].round(2),a[id0].round(2),'niveles',Counter(a[t<a].round(2)).most_common(4),'fondo',int(mar.sum()),flush=True)
  return dict(id=k,centro=pos,nivel=n,radio=r,L=L,p=p,t=t,a=a,h=h,d=d,mar=mar,costa=costa,paso=paso)
if __name__=='__main__':
 a=Lagunas();print('espacio',list(a.asfaltos),flush=True)
 for k in busca:v=a.escena(k)
