from biomas import *
from arcenes import proteger,nodos
def posiciones():
 p=xz.copy();tr=read(D/'B1/reubicadas.json');ix=np.array([v['ix']for v in tr]);p[ix]=[e['pos'] for e in tr]
 return p,ix
def bajos():
 t=np.load(C/'hu.npy');p,ix=posiciones()
 with np.load(C/'zonacosta.npz')as a:niv=a['agua'];dc=a['dc'];zona=a['zona']
 with np.load(C/'litoral.npz')as a:real=a['y']
 k=celda(*p.T);q=np.flatnonzero((abs(dc[k])<15)&(tipos!='carrizo')&(zona[k]>0)&(abs(real[k]-niv[k])<.15))
 g=celda(*p[q].T);d=suelo(p[q],t)-niv[g];problem=q[d<.01]
 print('nivel aparente',len(q),len(problem),Counter(tipos[problem]),'recolocadas',len(np.intersect1d(ix,problem)),flush=True)
 g=celda(*p[problem].T)
 print('por costa',Counter(zona[g]),'distribución',np.percentile(d,[0,1,5,50]))
 report=read(D/'rutaB1.json')
 for j in (13,17):
  u=np.array(report[j-1]['feet'])[::2];ind=np.flatnonzero(leng(p-u)<23);k0=celda(*p[ind].T)
  ss=suelo(p[ind],t)-niv[k0]
  print('foto',j,[(int(k),ns[mi[k]].split('/')[-1],float(v.round(3)),float(real[celda(*p[k])]),bool(k in ix),p[k].tolist())for k,v in zip(ind,ss)if v<.135])
def bordes():
 t=np.load(C/'hu.npy');b=read(D/'rutaB1.json')[19];u=np.array(b['feet'])[::2]
 with np.load(C/'campos.npz')as v:r=v['borde'];a=v['metros'];dz=v['otros'];p=v['p']
 d=leng(r[:,::2]-u);df=r[:,1]-suelo(r[:,::2],t)
 y=r[(d<48)&(df>.18)];idx=np.unique(tabla_nodo(y[:,::2])[0]);xy0=nodos(idx)
 G=proteger();det=G|(dz<12.)
 near=celda(*xy0.T)
 print('V20',len(y),len(xy0),'guardia',det[near].sum(),G[near].sum(),'tren',min(tren[near]),'vial previo',min(dz[near]),'firme',campo['firme'][near].sum())
 lejos=celda(*r[:,::2].T)
 for v in [~det[lejos],det[lejos]]:
  j=v&(df>.28)
  print('residuo m >.28',a[j].sum(),np.percentile(df[j],[0,50,90,100]),len(idx),flush=True)
 ids,k=tabla_nodo(p[:,::2]);prev=p[:,1]-suelo(p[:,::2],t)
 local=np.isin(ids,idx).any(1)
 for w,xy1 in zip(idx,xy0):
  a1=(ids[local]==w)*k[local];s=a1.sum(1);m=s>.04
  mx=np.min((prev[local][m]-.066)/s[m],initial=2.)
  if not det.ravel()[w] and mx>.05:print(xy1,round(float(mx),2),round(float((t-h).ravel()[w]),2))
if __name__=='__main__':bajos();bordes()
