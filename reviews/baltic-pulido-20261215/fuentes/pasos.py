from ribera import *
import scipy.ndimage as ndi
def modded(root):
 a={k:t.copy()for k,t in db.items() if k in ['vista','gravaV']}
 for k in a:
  a[k]=a[k][~np.isin(db[k+'id'],list(MLODS))]
 for i,f in MLODS.items():
  b=(root/'native/output'/f.name).read_bytes()
  t=od.ODOL.from_bytes(b,strict=True);assert not t.lod_errors
  v=materialize(t,pose(i),model(i))
  for k in a:a[k]=np.vstack([a[k],v[k]])
  q=tri(t.lods[0],pose(i));q=q[len(v['vista'])+len(v['gravaV']):]
  # Agregar piedras sólo como geometría visible. No asumir el orden de secciones.
  h=t.lods[0];ids=[]
  for s in h.sections:
   if s.texture_index>=0 and 'stone_tex' in h.textures[s.texture_index]:
    ids.extend([h.faces[e].vertex_indices for e in s.get_face_indices(h.faces)])
  if ids:a['gravaV']=np.vstack([a['gravaV'],np.array([xyz(q) for q in h.vertices])[ids]+pose(i)[3]])
 return a
def keypoints(d,x,z,step,n,observed):
 r=step*(n-1)/2.
 xx,zz=np.meshgrid(x+np.linspace(-r,r,n),z-np.linspace(-r,r,n))
 floor0=suelo(grid,xx,zz)
 g,h=('vista','gravaV') if observed else ('agua','grava')
 at=lambda t:raster(t[close(t,x,z,r)],x,z,step,n)
 w=at(d[g]);b=at(d[h])
 if observed and x==1428:
  b=np.maximum(b,at(tri(obj(oid).lods[0],pose(oid))))
 return w-np.maximum(floor0,b),w
def check(root):
 a=modded(root);save0={}
 for id0,x,z,scale,n in [('BOCA',1428,1154,.018,831),('CURVA',1451,1175,.05,631),('LAGO',1516,1383,.05,631),('LEMO',5654,5391,.043,671),('T105',11406,6771,.04,761),('SABA',6057,4499,.05,671),('T104',11345,6715,.05,671)]:
  scores=[]
  for k,(dataset,obs)in enumerate([(db,False),(db,True),(a,True)]):
   depth,water=keypoints(dataset,x,z,scale,n,obs)
   masks=depth>.002
   dist=ndi.distance_transform_edt(masks)*scale
   if k==0:actual=water
   if id0=='BOCA':
    # Diámetro libre continuo desde la cabecera hasta la poza, sin contar las zonas secas.
    tests=[]
    for r in np.arange(.025,2.1,.025):
     l,num=ndi.label(dist>r)
     same=np.intersect1d(l[int(n/2-3./scale)],l[int(n/2+3./scale)])
     if not any(same):break
     tests.append(r*2.)
   else:tests=[0]
   ls,num=ndi.label(masks)
   sizes=sorted((np.bincount(ls.ravel())[1:]*scale**2).tolist(),reverse=True)
   if k:
    diff=abs(water-actual)[masks&(actual>0)]
    if not len(diff):diff=np.array([0.])
   if k==1:begin=masks
   scores.append(dict(agua=round(np.sum(masks)*scale**2,3),piezas_mayores=[round(v,3)for v in sizes if v>.3][:4],paso_m=max(tests+[0]),cambio=round(np.sum(begin^masks)*scale**2,3)if k==2 else 0.,separacion_m=float(max(diff)) if k else 0.))
  save0[id0]=scores;print(id0,[q['agua']for q in scores],[round(q['paso_m'],2)for q in scores],round(scores[-1]['separacion_m'],3),scores[-1]['cambio'],scores[-1]['piezas_mayores'])
 save(root/'paso.json',save0)
if __name__=='__main__':check(P/sys.argv[1])
