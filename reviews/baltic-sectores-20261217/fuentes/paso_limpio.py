from corredores import *
def peatonal():
 q=red()
 for k,r in read(D/'pasosSur.json').items():
  q[k+'_puente']=np.array(r['eje'])
 for k,r in read(D/'embarque2/obra.json')['objetos'].items():
  q[k+'_tablado']=np.array([r['inicio'],r['fin']])
 return q
def acceso():
 a=peatonal();pasos=list(a.values())
 z=np.vstack([equi(p,1.3)for p in pasos])
 gr=grupo_lineas(pasos)
 q=buscar(np.array_split(z,19),1.19,gr,2.85,.15)
 ix=q['ix']
 print('nueva senda',len(ix),Counter(tipos[ix].tolist()),sum(q['libre']<.1),flush=True)
 np.savez_compressed(C/'andar.npz',**q)
def revisar_antes():
 hh=final()
 df=np.concatenate([suelo(pt,hh)-suelo(pt) for pt in np.array_split(xz,18)])
 rel=np.concatenate([raices[i,1]-suelo(xz[i])for i in np.array_split(np.arange(len(sel)),18)])
 np.savez_compressed(C/'apoyos.npz',df=df,rel=rel)
 for t in sorted(set(especie)-{''}):
  v=tipos==t
  w=np.abs(df)>.001
  print(t, np.count_nonzero(v&w),np.round(np.percentile(rel[v],[0,.1,1,50,99,99.9,100]),3),sum(v&(rel>.15)),sum(v&(rel<-.45)),flush=True)
  print('afectadas',np.percentile(df[v&w],[0,50,100]).round(3) if (v&w).any()else '')
 q=np.flatnonzero((tipos=='conifera')|(tipos=='frondosa'))
 pares=cKDTree(xz[q]).query_pairs(.67,output_type='ndarray')
 print('parejas',len(pares))
 np.save(C/'pares.npy',q[pares])
def solapes():
 with np.load(C/'alertas.npz')as z:
  ix=z['firme_ix'];fg=z['firme_libre'];i2=z['ferrocarril_ix']
  p=asfaltos()
  d=raices[ix,1]
  scale=np.linalg.norm(ob['matrix'][sel[ix],:3],axis=1)
  top=d+catarr('maxV',[0,0,0])[mi[ix],1]*scale
  i,j=p.tree.query_nearest(silueta(ix,max_alt=4.25),max_distance=.74,all_matches=False)
  z0=p.t[j,:,1].mean(1)
  ignore=np.zeros(len(ix),bool);ignore[i]=top[i]+.16<z0
  perm=np.flatnonzero(~ignore)
  print('firme activo',len(perm),Counter(tipos[ix[perm]].tolist()),'bajo',ignore.sum(),flush=True)
  print('ferro',np.c_[i2,raices[i2]],tipos[i2])
  np.save(C/'evitar.npy',ix[perm])
if __name__=='__main__':acceso();revisar_antes();solapes()
