from lectura import *
def extremos(k):
 t=capa(k)
 # Bordes no compartidos en el propio modelo o entre piezas. Los duplicados no cancelan una arista externa.
 a,b,c=t[:,0],t[:,1],t[:,2]
 # Las aristas de cada triángulo, en precisión de la geometría desplegada.
 p=np.vstack([a,b,c]);q=np.vstack([b,c,a])
 v=(p[:,0]>q[:,0])|((p[:,0]==q[:,0])&(p[:,2]>q[:,2]))
 a=p[v].copy();p[v]=q[v];q[v]=a
 arr=np.ascontiguousarray(np.column_stack([p,q]))
 names=arr.view(np.dtype((np.void,arr.itemsize*6))).reshape(-1)
 order=names.argsort();kk=names[order];seam=kk[1:]==kk[:-1]
 ii=order[~(np.r_[seam,False]|np.r_[False,seam])]
 # Todo punto donde la arista atraviesa X o Z enteros de malla o la diagonal X+Z.
 a=p[ii];b=q[ii];out=[a,b]
 for m,n in zip([a[:,0],a[:,2],a[:,0]+a[:,2]],[b[:,0],b[:,2],b[:,0]+b[:,2]]):
  low=np.floor(np.minimum(m,n)/6).astype(int);high=np.floor(np.maximum(m,n)/6).astype(int)
  for j in range(1,1+int(np.max(high-low))):
   ok=high-low>=j;dx=(6*(low[ok]+j)-m[ok])/(n[ok]-m[ok])
   out.append(a[ok]+dx[:,None]*(b[ok]-a[ok]))
 x=np.vstack(out)
 print(k,'triangulos, bordes y controles',len(t),len(ii),len(x))
 return x
def resguardo():
 # El plano de detalle se conserva completo bajo las piezas con lecho propio.
 ok=limites()['reserva'].copy()
 f=capa('fijos');ns=names+mdw['terreno']['catalogo']
 stone=np.array(['/misc/stones' in n for n in ns]);s=f[stone[f['model']]]['matrix'][:,9::2]
 for x,z in s:
  i,j=where(x,z);ok[max(0,i-1):i+2,max(0,j-1):j+2]=True
 for x,z,x1,z1 in [(2020,5340,2094,5435),(12130,8070,12288,8250),(11014,1268,11095,1350)]:
  i,j=where(x,z);r,c=where(x1,z1);ok[r-1:i+2,j-1:c+2]=1
 ok |= mascara(capa('gravaV'),.25)|mascara(capa('grava'),.25)
 ok[:3]=1;ok[-3:]=1;ok[:,:3]=1;ok[:,-3:]=1
 for v in gal:
  for a in v['frames'][:1]:
   for key,d in [('feet',3),('target',4)]:
    r,c=where(*a[key][::2]);ok[r-d:r+d+1,c-d:c+d+1]=1
 np.save(a0/'fixed.npy',ok)
 for k in ('vista','agua'):
  q=extremos(k);zz,xx=where(q[:,0],q[:,2]);u=(zz>=0)&(zz<2048)&(xx>=0)&(xx<2048)
  keep=~ndi.minimum_filter(ok,3)
  a=q[u][keep[zz[u],xx[u]]];np.save(a0/(k+'lim.npy'),a)
  print(k,len(a))
def ejes():
 tree=Path('E:/DayZ-Baltic-Build/v30-v11/design')
 files={}
 for nm in ['water_v3','streams_candidates']:
  files.update({r['properties'].get('id'):r['properties'] for r in read(tree/(nm+'.geojson'))['features']})
 cat=np.load(tree/'profiles.npz');data=[];rows=[]
 for k in cat:
  a=cat[k]
  if k not in files:continue
  rows.append(np.c_[a[:,1:3],np.full(len(a),len(data))]);data.append([k,files[k].get('name')])
 print('perfiles',len(rows),data[:3])
 np.save(a0/'ejes.npy',np.vstack(rows));save(a0/'rios.json',data)
if __name__=='__main__':resguardo();ejes()
