"""Inventario y colocación de la entrega. Se calcula y valida la matriz del ODOL instalado."""
from fincas_k import *
from anexos_k import COMP,RUTAS,PIEZAS,par,puesto,ramales,ADIC,completar,PARCHE
from despiece_k import FASES,RAIZ,posicion,implantar
from material_k import PREFIJO
from scipy.spatial import ConvexHull
from catalogo import vertices,caras,nearlod
CASAS={'K01':'Land_Baltic_Kingisepp_Market','K02':'Land_Baltic_Kingisepp_Depot'}
MODS=tuple(FASES)+COMP
ALTA0=19402542
PRIM={'K01':'mercado','K02':'nave','K11':'techo','K12':'puestos','K21':'carga','K03':'plaza','K04':'patio'}
FORMAS={k:PREFIJO+'/'+PIEZAS[k]+'.p3d' for k in MODS}
def asignar(k,build,ext):return build if k in FASES else ext
def propias(build,ext):
 datos={p:read(p/'pieza.json')for p in (build,ext)}
 alta=[]
 for i,k in enumerate(MODS):
  path=FORMAS[k]
  zona=asignar(k,build,ext)
  src=datos[zona]['ficheros'][PIEZAS[k]]
  m=posicion(k) if k in FASES else puesto(k,src['offset'])
  f=zona/'native/output'/Path(path).name
  assert sha(f)==src['odol']
  alta.append(dict(id=ALTA0+i,ref=k,path=path,uso=PRIM.get(k,'senda'),loc='Kingisepp',matrix=m,sha=src['odol']))
 return alta
def entradas(o):
 q=catalogo()[o['modelo']]
 a=np.array([v for v in q['entradas'].values()if abs(v[1])<.251])
 if not len(a):return []
 pt=eje(o['p'],o['g'],a[:,::2]-o['c'])
 return [(v,h,f)for v,h,f in zip(pt,o['altura']-cota(pt),a[:,1])]
def estructura_o(o):
 p=[sh.LineString([o['p'],u]).buffer(.931)for u,z,e in entradas(o)]
 return sh.union_all([o['vis'].buffer(.28)]+p)
def poblar():
 serie=[];plan=[];ocupado=[]
 for j,l in enumerate(de_serie(),len(MODS)):
  o=situar(l);n=o['modelo'];path=o['path']
  assert o['mascara']==0 and o['acera']>.39 and o['pista']>2.26 and o['tren']>1.59 and o['sendero']>2.04,l
  assert all(o['vis'].distance(x['vis'])>(.014 if 'cerca'==o['uso']==x['uso']else .30) for x in ocupado),o['ref']
  if o['uso']in ('vivienda','taller','comercio','servicio'):
   assert all(abs(z)<.129 for u,z,e in entradas(o)),(o['ref'],entradas(o))
  assert np.max(abs(o['m'][:9].reshape(3,3)@o['m'][:9].reshape(3,3).T-np.eye(3)))<.000002
  ocupado.append(o)
  uid=ALTA0+j;ref='P%03d'%(j-len(MODS)+1)
  serie.append(dict(id=uid,ref=ref,uso=o['uso'],loc='Kingisepp',path=path,matrix=o['m'],sha=o['sha']))
  plan.append(dict(ref=ref,rotulo=o['ref'],modelo=o['modelo'],centro=o['p'],portal=entradas(o),base=o['altura'],cambio=o['dh'],puertas=estructura_o(o).wkb_hex,vis=o['vis'].wkb_hex))
 return serie,plan
def movil(g,m):
 T=m[:9].reshape(3,3)
 return g@T+m[9:]
def superficies(o,ref=None):
 m=np.asarray(o['matrix'],float)
 if ref:
  b=(ref/'native/output'/Path(o['path']).name).read_bytes()
  assert code(b)==o['sha']
  mod=od.ODOL.from_bytes(b,strict=True)
 else:
  mod,v=leer(o['path']);assert v==o['sha'],o['path']
 out={}
 for name,res in [('vis',1),('geo',1.e13),('paso',3.e15)]:
  l=mod.lods[0] if name=='vis'else nearlod(mod,res)
  if l is None or not l.faces:continue
  p=movil(vertices(l,np.zeros(3)),m)[:,[0,2,1]]
  out[name]=p[np.array(list(caras(l)),int)]
 return out
def unir(tri,tol=.001):
 v=sh.polygons(tri[:,:,:2])
 return sh.union_all(v[sh.area(v)>1.e-7],grid_size=tol)
def proceder(root,build,ext):
 a=propias(build,ext);b,plan=poblar()
 area={};real={};gs={}
 for t in a+b:
  k=t['ref']
  if k not in MODS and t['uso'] not in ('vivienda','taller','comercio','servicio'):
   assert firma(Path('P:/')/t['path'])==t['sha']
   continue
  vals=superficies(t,asignar(k,build,ext)if k in MODS else None)
  for n,v in vals.items():
   real[k+'_'+n]=v
   if k in ('K03','K04')and n=='vis':
    # Suelo de apoyo y roderas se controlan por separado.
    c=v[:,:,2]-cota(v[:,:,:2])
    v=v[c.max(axis=1)>.058]
   if k in MODS and k not in RUTAS and n=='vis':gs[k]=v
   if k in RUTAS:
    if n=='vis':
     assert len(vals)==1
     dz=v[:,:,2]-cota(v[:,:,:2])
     assert dz.min()>.008 and dz.max()<.022,(k,dz.min(),dz.max())
    continue
   if n=='vis'and (k.startswith('P') or k in ('K11','K12','K21')):continue
   g=unir(v)
   if g.area>.002:area[k+'_'+n]=g.wkb_hex
  if k in MODS:print(k,'triángulos',[(n,len(q))for n,q in vals.items()],flush=True)
 for k in KM:
  pp=gs[k].reshape(-1,3)
  assert np.max(abs(taller(k,pp[:,:2])))<26
 with io.BytesIO()as f:
  np.savez(f,**real)
  grabar(root/'caras.npz',f.getvalue())
 save(root/'obra.json',dict(mundo=ANT['mundo'],terreno=ANT['terreno']['alturas'],nuevos=a+b,plan=plan,zonas=area,geometria=firma(root/'caras.npz'),lotes={p.name:sha(p/'pieza.json')for p in (build,ext)}))
 print('Registros',len(a),len(b),len(real),flush=True)
if __name__=='__main__':proceder(*(Z/a for a in sys.argv[1:4]))
