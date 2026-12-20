from krR5 import *
from pieN import reduce
krD=D/'Rk'
def baseKR(parts):
 n=16832396
 pts=np.unique(triangles(n,odol(n).lods[0],lambda k:True).reshape(-1,3),axis=0)
 x,z=pts[:,::2].T
 T=alturas(x,z)
 orig=np.vstack([originalN(i)[0]for i in ki])
 extra=np.vstack([parts[i][0]for i in ki])
 h=np.maximum(calc(orig,pts[:,::2]),T);h2=np.maximum(calc(extra,pts[:,::2]),T)
 delta=h2-h
 w=calc(np.vstack([parts[i][1]for i in ki]),pts[:,::2])
 stats=dict(id=n,vertices=len(pts),cubiertos_antes=int((pts[:,1]<h).sum()),cubiertos_ahora=int((pts[:,1]<h2).sum()),subida_m=float(delta.max()),cota_centro_m=float(alturas(np.array([pose(n)[3,0]]),np.array([pose(n)[3,2]]))[0]),agua_nueva=int((w>h2+.008).sum()))
 print('base',stats)
 return stats
def criba(partes):
 out={};rows={}
 for i,(t,w,_,u)in partes.items():
  g=originalN(i)[0]
  assert np.array_equal(t[:len(g)],g) and pose(i)[:3].tolist()==np.eye(3).tolist()
  assert i not in hcat and np.sum(tab['model']==item(i)['model'])==1
  assert catalog[i]['sha']==code(data(model(i)))
  red,err=reduce(t[len(g):],.006,.991)
  print(i,len(t),len(g),len(red),err)
  rows[str(i)]=dict(anteriores=len(g),adicionales=len(red),error_m=err)
  j=np.vstack([g,red])
  out[i]=(j,w,j,u)
 return out,rows
def verifyK(q):
 for n,t in q.items():
  assert t['segmentos']==1 and t['prof_min_m']>(.17 if n=='vista'else .10)
  assert t['ancho_m'][0]>(1.88 if n=='vista'else 1.49)
  assert t['max_expuesto_m']<-.06 and t['cambio_eje_m']<.02 and t['picos'][0][2]<25.
def runKR():
 cambiar(bajo)
 t=molde()
 u,det=criba(t)
 r=baseKR(u)
 now=evalK(u);verifyK(now)
 old=evalK({},False)
 c,L=trazado()[:2]
 assert old['vista']['max_expuesto_m']>.40 and old['contacto']['max_expuesto_m']>.34
 # Topología con las piezas de ambos extremos, conservando el solape de la línea de contacto.
 for j in [1,3]:
  a=sh.union_all(sh.polygons(np.vstack([t0[j]for t0 in [originalN(id_prev),*u.values(),originalN(id_next)]])[:,:,::2].astype('f4').astype(float)))
  print(j,a.geom_type,[(round(p.area,3),len(p.interiors))for p in sh.get_parts(a)])
 shape=sh.union_all(sh.polygons(np.vstack([ar[1]for ar in u.values()])[:,:,::2]))
 assert all(g.is_empty or not g.intersects(shape)for g in frag(5878,1237,49))
 wc=hum()
 assert np.min(np.linalg.norm(wc-[5877.,1236.],axis=1))>18.
 krD.mkdir(exist_ok=True)
 save(krD/'cauce.json',dict(largo_m=L,muestras=561,piezas=det,apoyo=r,antes=old,proyecto=now))
 for i,v in u.items():
  f=krD/(str(i)+'.npz')
  if not f.exists():np.savez(f,*v)
  with np.load(f)as a:assert all(np.array_equal(aa,b)for aa,b in zip(v,a.values()))
if __name__=='__main__':runKR()
