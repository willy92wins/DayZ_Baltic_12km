from seccionesQ import *
from abajoQ import wet0
idx=read(D/'Q/perfiles/indice.json')['zonas']
zonesR={r['id']:(r['x'],r['z'],r['side'])for r in idx}
catalog.update({int(i):r for i,r in read(D/'Q25f/catalogo.json').items()})
def mapaR(k,st=.081,margen=6.,get=actual):
 x,z,L=zonesR[k]
 width=L+2*margen;n=int(np.ceil(width/st))
 ids=[*extra(x,z,width)]
 if k in ('GIRO25','AL25','BA25'):ids.extend(range(16828857,16828863))
 return scene(x,z,width,n,get,ids)
def defects(d,k):
 X,Z,W,G,H,U,T=[d[a]for a in ('x','z','w','h','j','u','t')]
 x,z,L=zonesR[k]
 s=d['step']
 wet=W>G+.008
 out=edt(~wet)*s
 slope=np.hypot(*np.gradient(G,s))
 frame=(abs(X-x)<L*.5-.24)&(abs(Z-z)<L*.5-.24)
 bare=((G-T)>.007)&(slope>.75)&(out<5)&(out>.04)&frame
 water=wet&~ndi.binary_erosion(wet)
 raised=water&(W-G>.101)&frame
 p=contours(d,wet,1.08);p=p[(abs(p[:,0]-x)<L*.5-.56)&(abs(p[:,1]-z)<L*.5-.56)]
 def extrema(p,r):
  out=[]
  while len(p)>0:
   a=p[np.argmax(p[:,2])];out.append(a.round(3).tolist())
   p=p[lens(p[:,:2]-a[:2])>r]
   if len(out)==10:break
  return out
 def peaks2(mask,vals):return extrema(np.c_[X[mask],Z[mask],vals[mask]],3.)
 uv=extrema(p,3.8)
 return dict(angulos=uv,talud=peaks2(bare,slope),talud_m2=round(float(s*s*bare.sum()),3),expuesto=peaks2(raised,W-G),borde_m=round(float(raised.sum()*s),3))
def informeR():
 cambiar(bajo);rows={}
 for k in zonesR:
  d=mapaR(k,.071 if k!='GIRO25'else .09)
  a=defects(d,k);rows[k]=a
  print(k,[(int(x),int(z),round(v))for x,z,v in a['angulos']if v>=46],a['talud_m2'],a['borde_m'],flush=True)
 save(D/'censoR.json',rows)
if __name__=='__main__':informeR()
