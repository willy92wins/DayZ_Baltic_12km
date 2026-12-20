from perfilar import *
from ribazos_u import fisico,normales,ajustar_cantos
from piloto import files
import gzip
mdw=read(O/'Baltic-Natural.json')
G[:]=G0
registro={int(i):s for i,s in read(ent/'edicion/Natural-W.json')['modelos'].items()}
@lru_cache(None)
def editW():
 a=zipfile.ZipFile(ent/'edicion/Natural-W.zip')
 return a,json.loads(a.read('sha256.json'))
def actualW(i,k='odol'):
 if i not in registro:
  if k=='odol':return data(model(i))
  base=Path('E:/DayZ-Baltic-Build')
  de=base/'baltic-stream-gravel-finish-20261120/10'
  ca=base/'baltic-stream-forest-reaches-20261119'
  especiales=[(de/'native/output',de/'source/baltic_stream_pilot'),(ca/'native-models/output',ca/'fitted-source-10.0-0/source/baltic_stream_pilot')]
  for k in ['baltic-vruda-pond-outlet-20261201/models','baltic-water-visual-joins-20261202-r2/models','baltic-water-visual-joins-20261202-r1/models','baltic-true-stream-heads-20261202/models/kit-118']:
   folder=base/k;especiales.append((folder/'native/output',folder/'project'/world/'streams'))
  if i==19394363:
   folder=Path(os.environ['BALTIC_H'])/'lechos'
   assert sha(folder/Path(model(i)).name)==read(folder/'autor.json')['sha256']
   especiales.insert(0,(base/'baltic-accesses-20261212/kit118/native/output',folder))
  for root,folder in especiales+files():
   p=root/Path(model(i)).name;f=folder/p.name
   if p.is_file() and sha(p)==code(actualW(i)):
    if f.is_file():return f.read_bytes()
    if f.with_suffix('.p3d.gz').is_file():return gzip.decompress(f.with_suffix('.p3d.gz').read_bytes())
  raise ValueError(model(i))
 a,idx=editW();n=k+'/'+registro[i]['modelo'];b=a.read(n)
 assert code(b)==idx[n]
 if k=='odol':assert code(b)==registro[i]['despues']
 return b
def mW(i):return py.P3D(io.BytesIO(actualW(i,'mlod')))
def check(i):
 m=mW(i);p=ubicR(i)
 print(i,model(i),p,centro(i))
 for j,h in enumerate(m.lods):
  print(j,len(h.points),len(h.faces),Counter(f.texture.split(chr(92))[-1]for f in h.faces))
 h=m.lods[0]
 t=totria(h,[f for f in h.faces if 'gravel'in f.texture])+p
 c,d=zonaT('gravaV',*p[::2],58,True);c=c[d==i]
 print('comparar',np.max(abs(t.min((0,1))-c.min((0,1)))),np.max(abs(t.max((0,1))-c.max((0,1)))))
 lab=exterior(t)
 pts=lab.reshape((-1,3));dif=pts[:,1]-suelo1(pts[:,::2])
 sel=dif>.12
 if sel.any():
  q=pts[sel];print('vuelos',len(q),q.min(0).round(2),q.max(0).round(2),dif.max().round(2))
def exterior(t):
 a=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);key=np.unique(a.reshape(-1,3),axis=0,return_inverse=True)[1].reshape(-1,2)
 _,idx,n=np.unique(np.sort(key,axis=1),axis=0,return_index=True,return_counts=True)
 return a[idx[n==1]]
if __name__=='__main__':
 for i in [16829719,19394389,16828130,19399098,16828362]:check(i)
