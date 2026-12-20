from borde import *
from agrupar import parts
prior=Path(os.environ['PREV_C'])
registry={m['oid']:(m,PR/'agua/mlod') for m in read(PR/'evidencia/agua.json')}
registry.update({m['oid']:(m,prior/'modelos/mlod') for m in read(prior/'evidencia/finales/models.json')})
def getmodel(i):
 meta,path=registry[i];p=path/Path(meta['name']).name
 assert sha(p)==meta['source'] and hashlib.sha256(data(model(i))).hexdigest()==meta['compiled']
 assert np.array_equal(pose(i),np.array(meta['pose'])) and np.array_equal(pose(i)[:3],np.eye(3))
 return py.P3D(io.BytesIO(p.read_bytes()))
def author(n,t):
 i=zones[n][4];m=getmodel(i)
 pos=pose(i)[3]
 additions=t-pos
 old=np.max(np.abs(points(m.lods[0])),axis=0)
 extent=np.maximum(old,np.abs(additions.reshape(-1,3)).max(0))
 extent[1]+=.31
 for l in m.lods:
  if l.resolution<10:layer(l,additions,fj.GRAVEL)
  elif abs(l.resolution-3e15)<1e9:layer(l,additions,fj.BED,True)
  elif abs(l.resolution-1.e13)<1.e9:
   blocks(l,t,pos)
   count=len(l.selections)
   if i!=railID:l.properties['autocenter']='0'
 if i!=railID:
  for lod in (m.lods[0],m.lods[2]):
   for signs in [(-1,-1,-1),(-1,1,1),(1,1,-1),(1,-1,1)]:
    pt=py.Point();pt.coords=tuple(extent*signs);lod.points.append(pt)
 print(n,i,'bloques',count,'alcance',old.round(2),extent.round(2))
 return m,dict(zona=n,caras=len(t),piezas=count,fuente_mlod=registry[i][0]['source']),t
if __name__=='__main__':
 extend()
 cases=dict(np.load(P/'banco.npz'))
 bake(P/sys.argv[1],{zones[n][4]:author(n,t)for n,t in cases.items()})