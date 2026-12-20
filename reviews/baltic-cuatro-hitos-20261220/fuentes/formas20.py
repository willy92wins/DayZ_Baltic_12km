from campo20 import *
DZ=Path('P:/')
PRO=Z/'modelos'
RUT=read(EV/'origen5.json')['modelos'].copy()
RUT.update({k:'dz/structures/'+m+'.p3d' for k,m in zip(['Land_Castle_Wall1_End1','Land_Castle_Wall1_End2','Land_Wreck_Uaz','StaticObj_Wall_Fen2_6','StaticObj_Misc_ConcreteBlock2','StaticObj_Misc_BagFence_3m','StaticObj_Lamp_Ind'],['specific/castles/castle_wall1_end1','specific/castles/castle_wall1_end2','wrecks/vehicles/wreck_uaz','walls/wall_fen2_6','military/misc/misc_concreteblock2','military/misc/misc_bagfence_3m','industrial/misc/lamp_ind'])})
import csv
from lotes20 import via,ORIG,ESTATICOS
if ORIG.is_file():RUT.update(read(ORIG)['modelos'])
with (EV/'montaje-narva.csv').open(encoding='utf-8-sig',newline='')as f:
 NV=list(csv.DictReader(f,delimiter=';'))
 assert [int(r['Ref'])for r in NV]==list(range(1,22))
 for q in NV:
  name,p=q['Clase'],q['Modelo'].lower()
  if name in RUT:assert RUT[name]==p,(name,p,RUT[name])
  else:assert p.startswith('dz/');RUT[name]=p
SIMPLE={Path(n).stem:n for n in list(N)+list(RUT.values())if n.split('/')[0]in ('dz','koporie','mga_ctc','baltic_ladoga','kpribera','baltic_narva')}
def ruta(n):
 if n in RUT:return RUT[n]
 if n in SIMPLE:return SIMPLE[n]
 if n.endswith('.p3d'):return n
 if '/'in n:return 'dz/structures/'+n+'.p3d'
 raise KeyError(n)
LOTE=os.environ.get('BALTIC_4_PIEZAS','piezas07')
HITOS='dayz_baltic_12km_dev/tb/narva_trial/hitos20/'
def path(n):
 q=ruta(n)
 if q.startswith(HITOS):return Z/LOTE/'native/output'/Path(q).name
 if q.startswith('dz/'):return DZ/q
 if (q.startswith('mga_ctc/')or q.split('/')[0]in ESTATICOS)and ORIG.is_file():return via(q)
 return PRO/q
def xyz(v):return (v.x,v.y,v.z)
def mat(a=0,b=0,c=0):
 u,v,w=np.radians([a,b,c])
 ca,cb,cc=np.cos([u,v,w]);sa,sb,sc=np.sin([u,v,w])
 return np.array([[cc,sc,0],[-sc,cc,0],[0,0,1.]])@np.array([[1.,0,0],[0,cb,-sb],[0,sb,cb]])@np.array([[ca,0,-sa],[0,1.,0],[sa,0,ca]])
def giro(a):return mat(a)[::2,::2]
def caras(l):
 for t in l.faces:
  a=t.vertex_indices
  for i in range(2,len(a)):yield (a[0],a[i-1],a[i])
class Forma:
 def __init__(self,n,raw=None):
  self.n=n;self.r=ruta(n);b=path(n).read_bytes() if raw is None else raw;self.sha=code(b)
  m=od.ODOL.from_bytes(b,strict=True);assert not m.lod_errors
  self.c=np.array(xyz(m.model_info.bounding_center))
  self.auto=m.model_info.auto_center;self.icon=m.model_info.map_type
  self.v={};self.f={};self.pr={}
  for k,y in zip('VGWRF',[0,1e13,3e15,4e15,7e15]):
   l=m.lods[0]if not y else next((l for l in m.lods if abs(l.resolution/y-1)<1e-5),None)
   if not l or not l.faces:continue
   self.v[k]=np.asarray([xyz(q)for q in l.vertices],float).reshape(-1,3)+self.c
   self.f[k]=np.array(list(caras(l)),np.int32)
   if k=='G':self.pr=dict(l.named_properties)
  assert 'V'in self.v
 def aabb(self,t='V'):
  v=self.v[t];return np.stack([v.min(0),v.max(0)])
 def huella(self,t='G',base=2.3):
  v=self.v.get(t,self.v['V'])
  q=v[v[:,1]<base]
  return sh.convex_hull(sh.multipoints((q if len(q)>2 else v)[:,::2])).simplify(.015)
 def matrix(self,p,rot):
  return np.r_[rot.ravel(),np.array(p)+self.c@rot].astype('<f4')
 def mundo(self,m,t='V'):
  return (self.v[t]-self.c)@np.array(m[:9]).reshape(3,3)+np.array(m[9:])
 def log(self):
  return dict(path=self.r,sha=self.sha,centro=self.c,auto=self.auto,icono=self.icon,cajas={k:self.aabb(k).round(5)for k in self.v},triangulos={k:len(v)for k,v in self.f.items()},prop=self.pr)
@lru_cache(None)
def forma(n):return Forma(n)
def local_k():
 a=read(EV/'ensayo-koporie.json')['Objects'];ori=a[0];g=ori['ypr'][0]
 for i,e in enumerate(a):
  x,y,z=(np.array(e['pos'])-ori['pos'])@mat(g).T
  assert e['scale']==1 and e['ypr'][1:]==[0,0]
  yield i,e['name'],np.array([x,z]),y,e['ypr'][0]-g
if __name__=='__main__':
 inv={}
 for n in RUT:
  s=forma(n);inv[n]=s.log()
  a=s.aabb().round(2)
  print(n,','.join(f'{v:g}'for v in a.ravel()),' '.join(s.v),s.c.round(2) if np.linalg.norm(s.c)>.01 else '',flush=True)
 save(EV/'formas5.json',inv)
