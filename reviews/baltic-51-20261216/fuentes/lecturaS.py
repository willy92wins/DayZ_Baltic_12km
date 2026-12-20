from verRiosR import *
S=D/'S'
S.mkdir(exist_ok=True)
iT=19400239
ribS=[*range(16829902,16829907)]
anchorR={u['id']:u for u in read(D/'rutaR.json')}
def tabla():
 cambiar(bajo)
 print('IDs',list(reach(8430,7559,24.)))
 s=np.arange(-13.,17.01,.25)
 t=np.arange(-9.,9.01,.025)
 p=np.array([8430,7560])+s[:,None]*np.array([.70710678,-.70710678])
 q=p[:,None]+t[None,:,None]*np.array([.70710678,.70710678])
 g,w,r,u=[calc(np.vstack([final(i)[j]for i in ribS]),q)for j in range(4)]
 T=alturas(q[:,:,0],q[:,:,1])
 H=calc(final(iT)[0],q);P=calc(prim(iT)[0],q)
 A=calc(np.vstack([prim(i)[0]for i in ribS]),q)
 B0=calc(terrenoN(iT),q)
 z0=[g,T,P,B0];ym=np.max(z0,0);idm=np.argmax(z0,0)
 print('s  x z  t1 t2 ancho U max   material  cada .25m en sección, m sobre fondo')
 for j in range(0,len(s),4):
  mask=w[j]>ym[j]+.008
  if not mask.any():continue
  a,b=np.flatnonzero(mask)[[0,-1]]
  l=(a+b)//2
  ix=np.arange(max(l-100,0),min(l+101,721),10)
  print(f'{s[j]:3.0f} {p[j,0]:.1f} {p[j,1]:.1f} {t[a]:.1f} {t[b]:.1f} {mask.sum()*.025:.2f} {np.max(w[j]-ym[j]):.2f}', ''.join('gTPB'[e] for e in idm[j,ix]),*np.rint((ym[j,ix[::2]]-w[j,l])*100).astype(int))
 print('comprobacion vs segmentos',np.max(np.abs(np.maximum(H,T)-np.maximum.reduce([P,B0,T]))))
 print('g modificado',abs(g-A).max())
 print('Modelos',[(i,pose(i)[:3].round(5).tolist())for i in ribS[:1]])
if __name__=='__main__':tabla()
