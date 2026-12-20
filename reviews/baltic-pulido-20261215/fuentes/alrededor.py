from visor import *
from libro import enc,write,code
import zipfile
R=Path(os.environ['PULIDO']);E=R/'evidencia'
meta=read(E/'remate/agua/Baltic-Ribera.json');pers=read(E/'indice.json')
res={};hist={};diff={}
for d in ['caja01','enlaces02','agua','remate/agua']:
 m=read(E/d/'Baltic-Ribera.json')
 assert meta['mundo']==m['mundo']and meta['malla']==m['malla']
 hist[m['mapa']]=m
 diff[m['mapa']]=[k for k,r in meta['modelos_leidos'].items()if m['modelos_leidos'].get(k,{}).get('despues')!=r['despues']]
bounds={}
with zipfile.ZipFile(R/'edicion/Ribera.zip')as f:
 for k,r in meta['modelos_leidos'].items():
  i=int(k);name=model(i)
  assert name==r['modelo']
  b=f.read('odol/'+name);assert code(b)==r['despues'];o=od.ODOL.from_bytes(b,strict=True)
  m=pose(i)
  assert np.array_equal(m[:3],np.eye(3))
  v=tri(o.lods[0],m).reshape(-1,3)
  a=obj(i).model_info
  assert np.array_equal(xyz(a.bounding_center),xyz(o.model_info.bounding_center))
  low=np.minimum(v.min(0),xyz(a.bbox_min)+m[3])
  high=np.maximum(v.max(0),xyz(a.bbox_max)+m[3])
  bounds[k]=np.stack([low[::2],high[::2]])
assert len(bounds)==585 and len(diff[meta['mapa']])==0
for site in pers['items']:
 photo=site['frames'][0];version=photo['package']
 key=site['id'];points=np.array([photo['feet'][::2],photo['target'][::2]])
 lo=points.min(0);hi=points.max(0)
 def distance(rect):return float(np.linalg.norm(np.maximum(0,np.maximum(lo-rect[1],rect[0]-hi))))
 dd=[(distance(bounds[k]),k)for k in diff[version]]
 if not hist[version]['pbo'].get('narva_trial.pbo',{}).get('capas'):dd.append((distance(np.array([[9098,10319],[9153,10375]])),'Comuna'))
 positive=[k for k,b in bounds.items() if distance(b)<=12.]
 res[key]=dict(paquete=version,modelos_cercanos=positive,cambios_a_12m=[k for d,k in dd if d<=12.0],mas_cercano=min(dd)if dd else None)
old=[(v['mas_cercano'][0],k,v['mas_cercano'][1]) for k,v in res.items()if v['mas_cercano']]
print(len(old),len(res),sorted(old)[:6])
print('cambios',[(k,v['cambios_a_12m'][:5])for k,v in res.items()if v['cambios_a_12m']])
assert len(res)==46 and len(old)==42 and res['T105']['modelos_cercanos'] and '16828130' in res['T105']['modelos_cercanos']
write(E/'proximidad.json',enc(dict(criterio='Separación en planta al rectángulo entre la cámara y el objetivo. Se usan las cajas de los 585 modelos respecto a Cauce y el área pintada de la Comuna. No certifica el fondo de la imagen ni la equivalencia del render.',lugares=res)))
