from ribera_costera import *
from dibuja_costera import tierra
import verify_luga_native as vv
HX=np.array([1,Z+1,Z,-1,-Z-1,-Z])
tri=np.array([[1,1,0],[1,1,1],[0,1,1]])
def pie_y_pesos(p):
 x=p[:,0]/6.;z=2047.-p[:,1]/6.
 i,j=np.floor(x).astype('i'),np.floor(z).astype('i')
 s=i+Z*j;nx=x-i;ny=z-j
 u=np.minimum(nx,ny);v=np.maximum(nx,ny)
 return np.column_stack([s,s+np.where(nx>ny,1,Z),s+Z+1]),np.column_stack([1.-v,v-u,u])
def revisar():
 # Distinguir las plantas con un pie que se movería de las que solo atraviesan la caja de la celda con la copa.
 x=cargar()
 p=RUTA/'baltic_trial.wrp';data=p.read_bytes()
 r=read(RUTA/'wrp.json')
 assert code(data)==r['wrp']=='91e78baccacad6eda3ef2207ff9b985f7c1f1eea44f06c9ae5af1b734664ddf1'
 o=np.frombuffer(data,dtype=vv.DTYPE,count=r['objetos'],offset=r['offset'])
 cat=read(E/'especies.json')
 sel=np.flatnonzero(np.isin(o['model'],np.array(list(map(int,cat)))))
 assert len(sel)==2560580
 c=np.zeros((r['catalogo'],3))
 for j,u in cat.items():c[int(j)]=u['centro']
 mat=o['matrix'][sel].astype(float)
 pie=mat[:,9:]-np.einsum('ij,ijk->ik',c[o['model'][sel]],mat[:,:9].reshape(-1,3,3))
 assert np.min(pie[:,::2])>=0
 q=pie[:,::2]
 ids=np.flatnonzero(x['seguro'])
 d=np.zeros_like(x['seguro']);d.flat[ids]=True
 al=ndi.maximum_filter(d,7)
 ii=np.flatnonzero(al[cel(q)])
 ai,k=pie_y_pesos(q[ii])
 ok=d.ravel()[ai]&(k>1.e-10)
 tt=np.unique(ai[ok])
 assert x['vegetacion'].flat[tt].all()
 assert np.allclose((x['t'].ravel()[ai]*k).sum(1),tierra(x['t'],q[ii]),atol=1.e-10,rtol=0.)
 guardar=sel[ii]
 emp=WRK/'apoyos.npz'
 z=dict(grupo=ii,fila=guardar,modelo=o['model'][guardar],pie=pie[ii],indices=ai,pesos=k,id=o['ids'][guardar])
 if not emp.exists():np.savez_compressed(emp,**z)
 with np.load(emp)as f:
  for k,o in z.items():assert np.array_equal(f[k],o)
 print('Apoyos',len(ii),len(tt),'sin raíz',len(ids)-len(tt),Counter(cat[str(i)]['tipo']for i in z['modelo'][ok.any(1)]),flush=True)
 save(WRK/'apoyos.json',dict(entrada=sha(emp),mapa=r['wrp'],cantidad=len(ii)))
def datos():
 p=WRK/'apoyos.npz';assert sha(p)==read(WRK/'apoyos.json')['entrada']
 with np.load(p)as f:a={k:f[k]for k in f}
 return a
if __name__=='__main__':revisar()
