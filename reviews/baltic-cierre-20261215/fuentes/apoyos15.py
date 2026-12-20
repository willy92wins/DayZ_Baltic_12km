"""Comprueba el apoyo de las rutas a pie sobre los firmes anteriores y los añadidos al WRP."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import os,math,ast
from types import SimpleNamespace
from banco13 import *
import numpy as np
import shapely as sh
import piezas as own
import cauce13 as c
h=c.native()
def select(path,name,pin):
 assert sha(path)==pin
 tree=ast.parse(path.read_bytes());fn,=[f for f in tree.body if isinstance(f,ast.FunctionDef)and f.name==name]
 scope=dict(h=h,N=2048,math=math,np=np,sh=sh,b=globals().get('b'))
 exec(compile(ast.Module(body=[fn],type_ignores=[]),str(path),'exec'),scope)
 return scope[name]
b=SimpleNamespace(tri_sample=select(c.W/'tools/terrain/v30_common.py','tri_sample','6485307be67bde8ce3f2b37f597a3a1502fbf2ce19e9313b0d071a42468eb53f'),
                  checked_mesh=select(c.H/'rama17/navZC/bridges_zc.py','checked_mesh','45ee07953a1a4379228df560b91f6efc8947ad9b7afad76b234effd29865b94b'))
profile=select(c.H/'rama17/diagnostico-ZA9/measure.py','profile','48e1bbe107ef36f0e1fd28903bb1a04960856e384f65ec3dedc54b13db417f3f')
def vector(s):
 assert s.startswith('<') and s.endswith('>')
 xyz=[float(k) for k in s[1:-1].split(',')]
 assert len(xyz)==3 and np.isfinite(xyz).all()
 return xyz
def selected(tri,route):
 xy=tri[:,:,::2]
 x0,z0,x1,z1=route.bounds
 mask=((np.max(xy,axis=1)>=[x0-1,z0-1])&(np.min(xy,axis=1)<=[x1+1,z1+1])).all(axis=1)
 tri=tri[mask]
 if not len(tri):return None
 poly=sh.polygons(tri[:,:,::2])
 tri=tri[(sh.area(poly)>1e-8)&sh.intersects(poly,route)]
 return b.checked_mesh(tri) if len(tri) else None
Z=V
OLDKIT=Path(os.environ['BALTIC_V0'])
def current(lines):
 import piezas as own
 assert sha(Z/'obra04/certified.wrp')==WRP
 # Read actual physical faces within reach of the probes from the sealed object inventory.
 assert np.array_equal(own.g,h)
 models=own.fijos
 idx=np.flatnonzero(sh.dwithin(sh.points(models['matrix'][:,[9,11]]),lines,160.))
 tag=[];wet=[];surf=[];selected_models=[]
 for j in idx:
  r=models[j];name=own.names[r['model']]
  assert r['ids'] not in own.idxP
  loaded=own.data(name);obj=own.od.ODOL.from_bytes(loaded,strict=True);assert not obj.lod_errors
  m=r['matrix'].reshape(4,3)
  if '/rail/' in name or '/via/' in name or '/pavement/' in name:
   if '/rail/'in name:tag.append(name.split('/')[-1])
   for layer in obj.lods:
    if abs(layer.resolution-3e15)<1e9:surf.append(own.tri(layer,m))
  else:
   out=own.materialize(obj,m,name)
   if 'agua'in out:wet.append(out['agua'])
   if 'grava'in out:surf.append(out['grava'])
  selected_models.append([r['ids'].item(),name,code(loaded)])
 print('actuales',len(selected_models),len(tag))
 return np.concatenate([np.empty((0,3,3))]+[t for t in surf if t.size]),np.concatenate([t for t in wet if t.size]),tag,selected_models
def check(part):
 root=Z/'mundo04/final'
 info=get(root/('grafo-'+part+'.json'));rec=info['receipt']
 job=get(Path(rec['path']));assert sha(Path(rec['path']))==rec['receipt']
 path,=[Path(v['path'])for k,v in job['files'].items()if v['sha256']==info['log']and k.endswith('.log')]
 assert sha(path)==info['log']and rec['wrp']==WRP

 rows=path.read_text('utf-8-sig').splitlines()


 lines=[sh.LineString(np.array([vector(s.split(';')[3]) for s in rows if s.startswith('P;'+k+';')])[:,::2])for k in list(info['failed_routes'])+[key for key in info['new']if not key.endswith('_none')]]
 pieces,water,models,inventory=current(sh.union_all(lines))
 tri=pieces
 result={}
 for label in list(info['failed_routes'])+[k for k in info['new']if not k.endswith('_none')]:
  coords=[vector(line.split(';')[3])for line in rows if line.startswith('P;'+label+';')]
  if len(coords)<2:
   print('Sin ruta',label);continue
  route=sh.LineString(np.array(coords)[:,::2])
  wet=selected(water,route)
  road=selected(tri,route)
  if road is None:assert label=='changed_bank_07' or label.startswith('road13')
  stats,chunks=profile(None,coords,road,wet)
  assert abs(route.length-stats['total_m'])<1e-5
  stats['agua_mayor_5cm_m']=sum(v['length'] for v in chunks if np.mean(v['water_minus_support'])>.05)
  stats['tramos_sin_apoyo']=len([v for v in chunks if np.mean(v['water_minus_support'])>.05 and v['deck']])
  result[label]=stats
  print(label,*(round(stats[x],4)for x in ('total_m','wet_m','wet_missing_m','dry_missing_m','largest_support_step','water_minus_support')))
 out=dict(tracks=models,source=sha(root/('grafo-'+part+'.json')),log=info['log'],wrp=WRP,modelos=inventory,altura=sha(V/'terrenoT.npy'),routes=result)
 put(root/('completo-'+part+'.json'),(json.dumps(out,ensure_ascii=False,allow_nan=False,default=lambda n:n.item(),indent=2)+'\n').encode())
if __name__=='__main__':check(*sys.argv[1:])
