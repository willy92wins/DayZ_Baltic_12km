from perfilar_grava import *
from dataclasses import dataclass
tfin=np.load(C/'hv.npy')
arr=read(D/'extremos_actuales.json')
hormigon=r'dz\structures_bliss\data\concrete\concrete_dark_01_co.paa'
@lru_cache(60)
def anillo(n):
 g=ff.py.P3D(io.BytesIO(actuante(n))).lods[0]
 f=[vertex(g,q)+reg[n]['origin']for q in g.faces if q.texture==ff.GRAVEL and np.ptp(vertex(g,q)[:,1])>.1]
 return np.array(f)
def vecina(q):
 v=arr[q['otros']];n=v['nombre'];p0,p1,p2=np.array(v['p'])
 assert v['tipo']=='boca-jct' and n.startswith('jct_')
 ff0=anillo(n);part=ff0[leng(ff0-p0).min(1)<.00008].reshape(-1,3)
 pt=np.unique(part[(leng(part-p0)>.001)&(abs(part[:,1]-p0[1])<.0002)],axis=0)
 assert len(pt)==1 and abs(pt[0,1]-p0[1])<.0001
 vecino=pt[0]-p0
 return p0,unit(vecino),float(leng(vecino))
def informacion():
 qs=[q for q in arr if q['tipo']=='boca-cal']
 dd=[]
 for q in qs:
  p,v,d=vecina(q)
  u=np.array(q['fuera']);a,b,_=np.array(q['p']);e=unit((b-a)*ff.VEC)
  qi=p+v*min(1.7,d*.92)
  dd.append([d,v[::2]@u,v@e,q['altura'],qi[1]-suelo(qi[None,::2],tfin)[0],b[1]-suelo(b[None,::2],tfin)[0]])
 print('perfiles',len(dd),'rango',np.round(np.percentile(dd,[0,5,50,95,100],axis=0),3))
 print('especiales',[(q['nombre'],np.round(d,2))for q,d in zip(qs,dd)if d[1]<.8 or d[0]<.95][:9])
 print('altas',sum(x[3]>.16 for x in dd),sum(x[5]>.005 for x in dd))
if __name__=='__main__':informacion()
