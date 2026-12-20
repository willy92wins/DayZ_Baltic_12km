"""Recolocación del haya 17055689 en la misma franja verde. La matriz conserva
las nueve componentes lineales y el residuo del pivote sobre la cota del WRP."""
from paso import *
from emplazamiento import odol
HAYA=17055689
PUNTO=(-14.08,-37.72)
def muestra(t):
 return np.frombuffer(struct.pack('<12f',*t),dtype='<f4').copy()
def simbolo(t):
 return struct.pack('<IIff',0,HAYA,t[9],t[11])
def ajuste(h,mat):
 assert code(h.tobytes())==BASE['terreno']['alturas']
 frente=read(T/'anden.json')
 assert frente['mundo']==BASE['mundo']
 ori,=[e for e in frente['otros']if e['i']==HAYA]
 assert ori['n']=='dz/plants_bliss/tree/t_fagussylvatica_2s_summer.p3d' and np.array_equal(mat,ori['m'])
 antes=muestra(mat);despues=antes.copy()
 despues[9::2]=xz(PUNTO)
 ab=np.stack([m[9::2]for m in (antes,despues)]).astype(float)
 cotas=coords(h,ab)
 despues[10]=float(antes[10])+cotas[1]-cotas[0]
 off=[float(m[10])-y for m,y in zip((antes,despues),cotas)]
 assert abs(off[0]-off[1])<.000002 and np.min(coords(h,np.linspace(*ab,19)))>4.5
 assert np.max(abs(np.diff(cotas)))<.34
 path=Path('P:/')/ori['n']
 obj=od.ODOL.from_bytes(path.read_bytes(),strict=True)
 andenes=sh.union_all([sh.Polygon(np.asarray(t)[:,:2])for t in frente['plataforma']])
 # «via» en la extracción incluye la rampa de madera. Medir ambas por separado.
 carril=[];tablones=[]
 for t in frente['via']:
  q=np.asarray(t)[:,:2]
  (tablones if q[:,0].max()<-3. and q[:,1].min()>-32 else carril).append(sh.Polygon(q))
 via=sh.union_all(carril);rampa=sh.union_all(tablones)
 assert np.allclose(rampa.bounds,[-5.40,-31.78,-3.14,-25.5],atol=.07),rampa.bounds
 paso=sh.LineString(RUTA_PIE)
 def puntos(lod,m):
  return local(vertices(lod,np.zeros(3))@m[:9].astype(float).reshape(3,3)+m[9:])
 def sombra(p):return sh.MultiPoint(p[:,:2]).convex_hull
 def medidas(m):
  tronco=puntos(nearlod(obj,1e13),m)
  geo=sombra(tronco)
  visual=np.vstack([puntos(nearlod(obj,i),m)for i in range(1,5)])
  ojos=visual[visual[:,2]<2.7]
  return dict(geo_a_paso=geo.distance(paso),tronco_a_paso=sombra(tronco[tronco[:,2]<2.7]).distance(paso),
   visual_a_anden=sombra(visual).distance(andenes),bajo_a_anden=sombra(ojos).distance(andenes),
   visual_a_via=sombra(visual).distance(via),visual_a_rampa=sombra(visual).distance(rampa),x_max=float(visual[:,0].max()),base=float(visual[:,2].min()))
 ini=medidas(antes);fin=medidas(despues)
 print('antes',ini,'después',fin,flush=True)
 assert fin['x_max']<-5.6 and fin['geo_a_paso']>5. and fin['bajo_a_anden']>.45 and fin['visual_a_via']>3. and fin['visual_a_rampa']>.5 and fin['visual_a_anden']>.15
 # Contraprueba sobre la cámara del andén y radios a cuatro puntos del cuadrante.
 def tapa(m):
  pts=puntos(nearlod(obj,1),m)
  tri=pts[np.array(list(caras(nearlod(obj,1))),int)]
  a=np.array([-3.76,-40.3,2.1])
  return [len(recta(tri,a,[x,-5.12,z]))for x,z in [(0,12.437),(-1.,12.437),(1.,12.437),(0.,13.39),(0.,11.41)]]
 initial=tapa(antes);final=tapa(despues)
 print('rayos al reloj antes y después',initial,final,flush=True)
 assert sum(initial)>0 and sum(final)==0
 p=sh.Point(local(despues[9:])[:2])
 cercanos={}
 for e in frente['otros']:
  if e['i']==HAYA:continue
  dist=p.distance(sh.Point(e['pos'][:2]))
  if dist>16:continue
  if e['n'].startswith(WORLD+'/locales/'):
   lod=odol(e['n']).lods[0]
   pt=puntos(lod,np.asarray(e['m']))
   dist=p.distance(sh.union_all([sh.Polygon(pt[list(f.vertex_indices),:2]) for f in lod.faces]))
  elif '/wrecks/'in e['n']:
   lod=od.ODOL.from_bytes((Path('P:/')/e['n']).read_bytes(),strict=True).lods[0]
   dist=p.distance(sombra(puntos(lod,np.asarray(e['m']))))
  cercanos[e['i']]=dist
 print('entorno',cercanos,flush=True)
 assert min(cercanos.values())>3.5 and cercanos[19402476]>4. and cercanos[19401654]>3.9
 return dict(id=HAYA,path=ori['n'],modelo=sha(path),antes=antes,despues=despues,
  local_antes=local(antes[9:]),local_despues=local(despues[9:]),metros=np.linalg.norm(ab[1]-ab[0]),
  cotas=cotas,pivote_sobre_suelo=off,antes_m=ini,despues_m=fin,rayos_antes=initial,rayos_despues=final,
  distancias=cercanos,icono_original=simbolo(antes).hex(),icono_repuesto=simbolo(despues).hex())
if __name__=='__main__':
 ori,=[e for e in read(T/'anden.json')['otros']if e['i']==HAYA]
 ajuste(np.load(T/'alturas.npy'),np.asarray(ori['m']))
