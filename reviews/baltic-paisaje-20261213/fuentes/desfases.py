from contacto import *
def tabla():
 f=np.load('secciones.npz');x,z=f['p'].transpose(2,0,1)
 e=np.load('ejes.npy')[f['id']];names=read('perfiles.json')
 g=np.load('nuevo.npy')
 wet=[np.max(np.maximum(f['agua'],.75)-np.maximum(suelo(v,x,z),f['grava']),axis=1)>0 for v in (h,g)]
 assert not (wet[0]&~wet[1]).any()
 missing=e[~wet[1]]
 top=np.load('lamina15.npy',mmap_mode='r')
 pts=[];material=np.load('restricciones.npz')
 for a in range(0,len(top),128):
  i,j=np.nonzero(top[a:a+128]>0)
  i+=a
  ok=suelo(g,j*1.5,12282.-1.5*i)<top[i,j]-.001
  pts.append(np.column_stack([j[ok]*1.5,12282.-1.5*i[ok]]))
 q=np.vstack(pts);tree=cKDTree(q)
 dist,ix=tree.query(missing[:,:2])
 gr=np.load('lechos.npy',mmap_mode='r')
 dd,_=cKDTree(gr[:,0,::2]).query(missing[:,:2])
 rows=[]
 for a,b,v,uv in zip(missing,dist,q[ix],dd):
  j,i=np.rint([a[0]/6,2047-a[1]/6]).astype(int)
  region=np.s_[i-3:i+4,j-3:j+4]
  mask=[k for k in ['firme','tren','grava','apoyos','humedal','reserva'] if material[k][region].any()]
  rows.append(dict(cauce=names[int(a[-1])]['key'],nombre=names[int(a[-1])]['nombre'],s=int(a[6]),x=round(a[0],1),z=round(a[1],1),distancia=round(b,1),cerca=v.tolist(),lecho=round(uv,1),limite=mask,cambio=int(np.count_nonzero(h[region]!=g[region]))))
 print('liquido',np.sum(~wet[0]),np.sum(~wet[1]),np.percentile(dist,[10,25,50,75,90,100]).round(1))
 print('por cauce',Counter(t['cauce'] for t in rows).most_common(10))
 print('alejados',sorted([(round(t['distancia'],1),t['cauce'],t['x'],t['z'])for t in rows],reverse=True)[:5])
 print('infra',Counter(k for t in rows for k in t['limite']))
 save('desfases.json',dict(antes=int(np.sum(~wet[0])),ahora=len(rows),nuevos=0,distancia_dentro_15m=int((dist<=15).sum()),distancia_dentro_35m=int((dist<=35).sum()),localizaciones=rows))
if __name__=='__main__':tabla()
