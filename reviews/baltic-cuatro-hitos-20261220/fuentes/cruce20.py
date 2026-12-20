"""Calzada y colisiones. Leer el pavimento ODOL y los objetos que realmente han llegado al WRP."""
from cuatro import *
from barrio20 import *
from odol_reader import ODOL
from plata20 import via
def control(sector=None):
 info=read(Z/'verde08/obra.json' if not sector else sector/'seleccion.json')
 h=alturas()[0];nuevos=info['nuevos'];fin=None
 ant=obj()
 if sector:
  ficha=read(sector/'wrp.json')
  medios=ens.Mundo(sector/'intervencion/nativo/output'/WRP)
  assert code(medios.buf)==read(sector/'intervencion/recibo.json')['salida']
  rutas,_=ens.nombres_finales(leer_mundo(),medios,dict(info,nuevos=info['nuevos']+[v for v in info['cambios']if 'prevpath'in v]))
  assert len(rutas)==ficha['catalogo'] and ens.inventario(rutas)==ficha['inventario']
  assert vv.LARGE_MODEL_INVENTORIES.setdefault(len(rutas),ficha['inventario'])==ficha['inventario']
  fin=ens.Mundo(sector/'final'/WRP)
  assert fin.n==rutas
  assert code(fin.buf)==read(sector/'wrp.json')['wrp']and code(fin.carretera)==ANT['terreno']['red']
  h=fin.h;nuevos=read(sector/'registro.json')
  assert all(q['id']==fin.obj[q['indice']]['ids']and np.array_equal(q['matrix'],fin.obj[q['indice']]['matrix'])for q in nuevos)
 assert info['terreno']==code(h.tobytes())
 # Todas las celdas trianguladas incidentes en cualquier muestra modificada.
 i,j=np.where(h!=H);p=np.c_[j,2047-i]*6.
 celdas=sh.union_all(sh.polygons(p[:,None,:]+np.array([[0,6],[6,0],[6,-6],[0,-6],[-6,0],[-6,6]])))
 assert not np.any((fijos()[0]|fijos()[1])&(h!=H))
 rows=ant[(np.abs(ant['matrix'][:,9]-2419)<220)&(np.abs(ant['matrix'][:,11]-6890)<94)]
 if fin:
  actuales={int(o['ids']):o for o in fin.obj[(np.abs(fin.obj['matrix'][:,9]-2419)<220)&(np.abs(fin.obj['matrix'][:,11]-6890)<94)]}
  for o in rows:assert o.tobytes()==actuales[int(o['ids'])].tobytes()
 suelo=[];puentes=[];vias={};ta=table(BASE/PBO)[1]
 with (BASE/PBO).open('rb') as f:
  for o in rows:
   n=N[o['model']];uid=int(o['ids']);m=o['matrix']
   if '/pavement/narva_'in n:
    b=get(f,ta[n.split('narva_trial/')[-1]])
   elif n.endswith('/bridge_metal_25.p3d'):
    puentes.append(uid)
    b=(Path('P:/')/n).read_bytes()
   else:continue
   ob=ODOL.from_bytes(b,strict=True)
   assert not ob.lod_errors
   t,=[t for t in ob.lods if abs(t.resolution/3e15-1)<.00001]
   v=np.array([[p.x,p.y,p.z]for p in t.vertices])@m[:9].reshape((3,3))+m[9:]
   tr=v[np.array(list(caras(t)))]
   w=sh.union_all(sh.polygons(tr[:,:,[0,2]]))
   assert w.area>0
   vias[str(uid)]=dict(path=n,sha=code(b),triangulos=len(tr),area=w.area)
   suelo.append(w)
 assert len(puentes)==9
 union=sh.union_all(suelo);dist=celdas.distance(union)
 if dist<=.00001:print('Contacto con variación de cota',[(q['path'],round(p.intersection(celdas).area,3))for q,p in zip(vias.values(),suelo)if p.intersects(celdas)])
 assert dist>.00001
 medidas={}
 for q in nuevos:
  if q['zona']not in ('W','E'):continue
  s=forma(q['nombre']);assert s.sha==q['sha']
  if 'G'not in s.v:continue
  v=s.mundo(q['matrix'],'G')
  circ=sh.convex_hull(sh.multipoints(v[:,::2]))
  d=circ.distance(union)
  assert d>0.,(q['ref'],d)
  medidas[q['ref']]=round(d,5)
 # Al desplazar provisionalmente el portón al tablero se debe detectar la obstrucción.
 prueba=next(q for q in nuevos if q['ref']=='L0000')
 f=planta(prueba)
 bloquea=f.intersection(union).area;interior=aff.translate(f,0.,-13.6).intersection(union).area
 assert bloquea==0. and interior>3.
 print('Contactos',len(medidas),sorted(medidas.items(),key=lambda g:g[1])[:5],'suelo',round(dist,3),'puentes',len(puentes),'calzadas',len(suelo),'control negativo',round(interior,3))
 if sector:
  d=read(sector/'recorridos.json')
  assert d['mundo']==code(fin.buf) and len(d['recorridos'])==21
  for r in d['recorridos']:
   if r['lugar']in 'WE':assert r['torso']>.38 and r['cambio']<.022,r['prueba']
  save(sector/'calzada.json',dict(mundo=code(fin.buf),red=code(fin.carretera),originales_intactos=len(rows),vias=vias,puentes=puentes,separacion_tierra=dist,distancias=medidas,negativo_m2=interior,solape_m2=bloquea))
if __name__=='__main__':control(Z/sys.argv[1]if len(sys.argv)>1 else None)
