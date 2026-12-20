from escena import *
plantas=np.array([i for i,n in enumerate(ns) if n.startswith('dz/plants')],int)
def tipo(name):
 n=Path(name).stem
 if n.startswith('d_'):return 'tronco'
 if n.startswith('b_phragmites'):return 'carrizo'
 if n.startswith('b_'):return 'matorral'
 if n.startswith(('t_picea','t_pinus','t_larix')):return 'conifera'
 return 'frondosa'
def catalogo():
 datos={}
 for i in plantas:
  n=ns[i];raw=recurso(n);a=od.ODOL.from_bytes(raw,strict=True)
  assert not a.lod_errors,n
  c=xyz(a.model_info.bounding_center)
  l=a.lods[0]
  q=np.array([xyz(v)for v in l.vertices])+c
  fis=next((k for k in a.lods if abs(k.resolution-1.e13)<1.e7),None)
  pf=np.array([xyz(v)for v in fis.vertices])+c if fis and len(fis.vertices)else np.zeros((1,3))
  esp=tipo(n)
  abajo=pf[pf[:,1]<2.7]
  visual=q[q[:,1]<2.35]
  def radio(b):return float(np.max(np.linalg.norm(b[:,::2],axis=1),initial=0))
  res=[len(k.faces) for k in a.lods if k.resolution<1000]
  datos[str(i)]=dict(modelo=n,tipo=esp,sha=code(raw),centro=c.tolist(),minP=pf.min(0).tolist(),maxP=pf.max(0).tolist(),minV=q.min(0).tolist(),maxV=q.max(0).tolist(),radio=radio(abajo),radioV=radio(visual),copa=radio(q),caras=res,vertices=len(q),contacto=len(pf),cuenta=reg[i])
  if n.startswith('dz/plants_bliss/tree/d_'):print(i,esp,len(q),len(pf),[round(x,2)for x in [radio(abajo),radio(visual)]])
 save(E/'especies.json',datos)
 print('modelos',len(datos),flush=True)
def catarr(prop,defs=0,dtype=float):
 c=np.array([defs]*len(ns),dtype=dtype)
 for i,a in cat.items():c[int(i)]=a[prop]
 return c
def puntos(sel):
 tr=ob['matrix'][sel].astype(float);mod=ob['model'][sel]
 return tr[:,9:]-np.einsum('ij,ijk->ik',centros[mod],tr[:,:9].reshape(-1,3,3))
def recuento():
 sel=np.flatnonzero(especie[ob['model']]!='')
 a=puntos(sel);v=especie[ob['model'][sel]]
 assert len(sel)==sum(reg[i]for i in plantas)==2560580
 scale=np.linalg.norm(ob['matrix'][sel,:3],axis=1)
 err=a[:,1]-altura(a[:,0],a[:,2])
 print('escalas',np.round(np.percentile(scale,[0,1,25,50,90,100]),3))
 for t in sorted(set(v)):
  k=v==t
  print(t,int(k.sum()),np.round(np.percentile(err[k],[0,.1,1,50,99,99.9,100]),3))
 np.save(C/'plantas.npy',sel.astype('i'))
 np.save(C/'pies.npy',a.astype('f'))
if __name__=='__main__':catalogo()
if (E/'especies.json').exists():
 cat=read(E/'especies.json')
 centros=catarr('centro',[0.,0.,0.]);especie=catarr('tipo','',dtype='U12')
 if __name__=='__main__':recuento()
if (C/'pies.npy').is_file():
 sel=np.load(C/'plantas.npy',mmap_mode='r')
 raices=np.load(C/'pies.npy',mmap_mode='r')
 xz=np.ascontiguousarray(raices[:,::2])
 mi=ob['model'][sel]
 tipos=especie[mi]
