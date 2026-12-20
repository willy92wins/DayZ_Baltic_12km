from relectura_z import *
from territorio import *
from geometria import xyz
def leer(n):
 p=D/n
 meta=read(p/'Baltic-Recorrido.json')
 assert meta['padre']==mdw['mapa'] and not meta['capas']
 assert sha(p/'edicion.npz')==meta['terreno']['edicion']
 e=np.load(p/'edicion.npz')
 h=G0.copy()
 assert np.array_equal(h[e['row'],e['col']],e['antes'])
 h[e['row'],e['col']]=e['ahora']
 return meta,h,read(p/'grupo.json')
def compare():
 fin,H,L=leer('acabado')
 S=names+mdw['terreno']['catalogo']
 fixed=np.load(a0/'fijos.npy')
 out={}
 targets={f['id'] for f in read(D/'rutaF.json')}
 for n,t in [('cauces','Y'),('llanos','X')]:
  a,h,r=leer(n)
  assert set(r)<=set(L)
  changed=[k for k in L if k not in r or r[k]['compiled']!=L[k]['compiled']]
  z,x=np.where(h!=H);cent=np.c_[x*6,12282-z*6]
  # Cota inferior conservadora. Una celda completa a cada lado cubre todas las raíces interpoladas.
  boxes=[(cent-6,cent+6)]
  for i in changed:
   k=int(i);name=L[i]['name'];inst=fixed[fixed['model']==S.index(name)]
   assert len(inst)>0 and k in inst['ids']
   for row in inst:
    mat=row['matrix'].reshape(4,3).astype(float)
    for group in [r,L]:
     if i not in group:
      source=actualW(k);assert code(source)==fin['modelos_leidos'][i]['antes']
     else:
      source=arch(group[i]).read_bytes();assert code(source)==group[i]['compiled']
     raw=load(k,source)
     for lod in raw.lods:
      if len(lod.vertices):
       pts=(np.array([xyz(q)for q in lod.vertices])@mat[:3]+mat[3])[:,::2]
       boxes.append((pts.min(0)[None,:],pts.max(0)[None,:]))
  lo,hi=(np.vstack(a) for a in zip(*boxes))
  for shot in read(D/('ruta'+t+'.json')):
   key=shot['id']
   if key in targets:continue
   p=np.array(shot['target'])[::2]
   diff=np.maximum(0,np.maximum(lo-p,p-hi))
   dist=float(np.linalg.norm(diff,axis=1).min())
   out[key]=dict(version=a['mapa'],centro=p.tolist(),cota_inferior_m=round(dist,2),cambios_p3d=changed,nodos=len(cent))
   print(key,t,len(changed),len(cent),round(dist,2))
   targets.add(key)
 assert len(out)==9
 save(D/'alcance_f.json',out)
if __name__=='__main__':compare()
