from saba_forma import *
def costa(t,x,z,step):
 # Isolíneas por las caras NW-SE. No inferir ángulos del píxel.
 iz=np.flatnonzero(((ndi.maximum_filter(t,2)>0)&(ndi.minimum_filter(t,2)<=0))[1:,1:])
 ids=iz+iz//(t.shape[1]-1)
 n=t.shape[1];ip=ids[:,None]+[0,1,n+1,n]
 it=np.vstack([ip[:,[0,1,2]],ip[:,[0,2,3]]])
 ij=it[:,[[0,1],[1,2],[2,0]]];g=t.ravel()[ij]
 borde=(g[:,:,0]>0)!=(g[:,:,1]>0)
 ix=ij[borde];v=g[borde];f=-v[:,0]/(v[:,1]-v[:,0])
 p=np.stack([x+(ix%n)[:,0]*step,z-(ix//n)[:,0]*step],1)
 p+=np.stack([np.diff(ix%n,axis=1).ravel(),-np.diff(ix//n,axis=1).ravel()],1)*(step*f[:,None])
 lines=sh.linestrings(p.round(7).reshape(-1,2,2))
 return [np.asarray(c.coords) for c in sh.get_parts(sh.line_merge(sh.multilinestrings(lines))) if c.length>3.]
def prueba(root,existente=True):
 t=np.load(root/'terreno.npy') if existente else molde()
 if existente:
  with np.load(root/'salida.npz')as r:o={k:r[k]for k in r.files}
 else:
  z=np.vstack([prim()[0],superficie()]);g=grava(t);o=dict(vista=z,agua=z,grava=g,gravaV=g)
 r=o['vista'];g=o['gravaV']
 eje=inv(np.linspace(-21.,30.,341),curva(np.linspace(-21.,30.,341)))
 for k,k2 in [('vista','gravaV'),('agua','grava')]:
  a=Plano(o[k]).top(eje,.65);b=np.maximum(Plano(o[k2]).top(eje),suelo(eje,t));print(k,'min',np.min(a-b),'cambio',max(abs(np.diff(a))),flush=True)
 x,z,step=4781.,5403.,.056
 xx=np.arange(x,4824.,step);zz=np.arange(z,5352.,-step)
 q=np.stack(np.meshgrid(xx,zz),-1).reshape(-1,2)
 native=suelo(q,t)
 m=Plano(r);bed=Plano(g)
 def sample(b):return np.concatenate([b.top(v)for v in np.array_split(q,11)])
 y=sample(m);soil=np.maximum(native,sample(bed));u,v=len(zz),len(xx)
 y0=sample(Plano(prim()[0]));old=suelo(q,np.load(C/'ht.npy'))
 sitio=[]
 for sea in [.65,.70,.75,.80,.85]:
  dif=(np.maximum(y,sea)-soil).reshape(u,v)
  a,b=ndi.label(dif>0,np.ones((3,3)));areas=sorted(np.bincount(a.ravel())[1:]*step**2,reverse=True)
  zona=costa(dif,x,z,step);curvas=[]
  for l in zona:
   if cum(l)[-1]<3.:continue
   p=equi(l,.20);ab=unit(p[5:]-p[:-5])
   giro=np.rad2deg(np.arccos(np.clip(np.sum(ab[:-5]*ab[5:],1),-1.,1.)))
   curvas+=list(zip(giro,p[5:-5]))
  picos=sorted(curvas,key=lambda u:-u[0])
  top=[]
  for d,l in picos:
   if all(leng(l-n)>2. for _,n in top):top.append((d,l))
   if len(top)>=6:break
  print(sea,'partes',np.round(areas[:5],4),'giros',[(round(d,1),p.round(1).tolist())for d,p in top[:4]],flush=True)
  sitio.append(dict(nivel=sea,areas=areas,picos=top,orillas=len(zona),extremo=top[0][0]))
 w=np.maximum(.85,y)>soil;prev=np.maximum(.85,y0)>old
 arbol=read(D/'nueve_final.json')
 dest=xz.copy();dest[[u['ix']for u in arbol]]=[u['pos'] for u in arbol]
 near=np.flatnonzero(leng(dest-[4800,5376])<24.)
 tr=cKDTree(q[w]);tr0=cKDTree(q[prev])
 d=tr.query(dest[near])[0];d0=tr0.query(dest[near])[0]
 rise=bed.top(dest[near])-suelo(dest[near],t);moj=near[((d<2.1)&(d<d0+.13))|(rise>-.07)]
 print('plantas',[(int(k),int(ob['ids'][sel[k]]),tipos[k].item() if hasattr(tipos[k],'item')else str(tipos[k]),dest[k].round(1).tolist(),round(tr0.query(dest[k])[0],2),round(tr.query(dest[k])[0],2),round(bed.top(dest[[k]])[0]-suelo(dest[[k]],t)[0],2))for k in moj])
 if existente:
  np.savez_compressed(root/'arena.npz',p=q[w].astype('f'),prev=q[prev].astype('f'),plantas=moj)
  save(root/'control.json',sitio)
 return sitio
if __name__=='__main__':prueba(D/sys.argv[1],len(sys.argv)==2)
