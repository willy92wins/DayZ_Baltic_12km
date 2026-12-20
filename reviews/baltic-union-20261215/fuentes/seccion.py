from ribera import *
import zipfile, json
from pathlib import Path
from collections import Counter
import scipy.ndimage as ndi
D=Path(os.environ['UNION_T']);R=Path(os.environ['UNION_DEST']);prev=Path(os.environ['PULIDO'])
source=prev/'edicion/Ribera.zip';base=read(O/'Baltic-Ribera.json')
k=base['modelos_leidos'][str(zt)]
assert k['modelo']==model(zt)
def actual(i,kind='odol'):
 name=model(i);info=base['modelos_leidos'].get(str(i))
 if not info:
  assert kind=='odol';return data(name)
 with zipfile.ZipFile(source)as a:
  b=a.read(kind+'/'+name)
  assert code(b)==json.loads(a.read('sha256.json'))[kind+'/'+name]
  if kind=='odol':assert code(b)==info['despues']
  return b
def code(b):return hashlib.sha256(b).hexdigest()
def load(i,b=None):
 if b is None:b=actual(i)
 m=od.ODOL.from_bytes(b,strict=True);assert not m.lod_errors
 return m
def splitlod(i,m):
 l=m.lods[0];v=np.array([xyz(q) for q in l.vertices])@pose(i)[:3]+pose(i)[3]
 out=defaultdict(list)
 for s in l.sections:
  n=l.textures[s.texture_index].split('\\')[-1] if s.texture_index>=0 else ''
  title=('flujo' if 'flowmap' in n else 'lago' if 'normalmap1' in n else 'lecho' if 'gravel' in n else 'cantos')
  for j in s.get_face_indices(l.faces):
   a=l.faces[j].vertex_indices
   out[title].extend([[a[0],x,y]for x,y in pairwise(a[1:])])
 return {t:v[ix]for t,ix in out.items()}
def scene(changes=None):
 changes=changes or {}
 a={'suelo':terrain(grid,1428,1154,12),'nativo':tri(obj(oid).lods[0],pose(oid)),'arroyo':only('vista',oid)}
 for i in [16817667,16817686,zt]:
  for key,val in splitlod(i,load(i,changes.get(i))).items():
   mask=close(val,1428,1154,10)
   if mask.any():a[key+str(i)[-2:]]=val[mask]
 return a
def water(q):return 'arroyo' in q or 'lago' in q or 'flujo' in q
def heights(a,pts):
 h={key:lamina(t,pts) for key,t in a.items()}
 wet=np.maximum.reduce([v for k,v in h.items()if water(k)])
 dry=np.maximum.reduce([v for k,v in h.items()if not water(k)])
 return h,wet,dry
def report(a):
 for k,t in a.items():
  print(k,len(t),np.round((t.min((0,1))-[1400,0,1100],t.max((0,1))-[1400,0,1100]),2).tolist())
 x,z=np.meshgrid(np.arange(1423,1434,.125),np.arange(1158,1149.98,-.25))
 p=np.c_[x.ravel(),z.ravel()]
 h,w,g=heights(a,p)
 k=np.array(list(a.keys()))[np.argmax(np.stack(list(h.values())),axis=0)]
 flag={name:c for name,c in zip(a,'TNnBWjoaXSVzRMGvcrd')}
 for name in a:
  flag[name]='~'if 'lago'in name else '=' if 'flujo'in name else '|' if name=='arroyo' else 'T'if name=='suelo'else 'N'if name=='nativo'else 's'if 'cantos'in name else name[-1]
 print(flag)
 gridc=np.array([flag[t]for t in k]).reshape(x.shape)
 for row,zz in zip(gridc,z[:,0]):print('%.2f '%(zz-1100),''.join(row))
if __name__=='__main__':report(scene())
