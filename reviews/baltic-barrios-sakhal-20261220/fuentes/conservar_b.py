"""Cruzar las 56 rutas de las fases inmediatas con los objetos añadidos o desplazados."""
from verificar_b import *
def rutas():
 # lugares16.py:12-22 y pasaje16.py:47-52. El último punto se almacena aparte.
 p=read(E16/'accesos.json')
 assert p['huellas']==27 and len(p['puntos'])==16
 for grupo in p['puntos']:
  k=grupo['indice'];a=M['oficios'][k-1]
  assert k==a['numero']and grupo['nombre']==a['nombre']
  for r in grupo['pasos']:
   g=sh.LineString(np.vstack([r['eje'],r['fin']])@giro(a['rumbo'])+a['centro'][::2])
   assert abs(g.length-r['largo_m'])<.10
   yield 'oficio',str(k)+'-'+str(r['id']),g
 # solar_k.py:3-4 y perfiles_king.py:52-55. El eje lateral del mercado es de signo inverso.
 base=REV.parent/'baltic-kingisepp-plaza-20261219/evidencia'
 poses={'K01':([3655.5,6871.],226.7),'K02':([3950.,6859.],84.9)}
 for name in ['paseo','recorridos','vereda']:
  data=read(base/(name+'.json'))
  if name=='vereda':assert data==M['calle_kingisepp']
  for r in data['rutas']:
   k=r['sitio']if name!='vereda'else 'K01'
   o,ang=poses[k];q1=np.array(r.get('camino',r.get('puntos')))
   assert q1.shape[1]==2
   yield 'mercado',k+'-'+r['ruta'],sh.LineString(q1@giro(-ang)+o)
 for a in read(ANT/'accesos.json')['casas']:
  yield 'piloto',a['lugar'],sh.LineString(np.array(a['pies'])[:,::2])
def verificar(caja):
 r=T/caja;m=read(r/MAN)
 assert sha(r/ADJ)==m['indices'][ADJ]
 datos=read(r/ADJ)
 areas=[];ids=[]
 for d in datos:
  if 'especie'in d:
   j=N.index(d['path']);s=ca.GR[j];p=np.array(d['raiz'])[::2]
   g=sh.Point(p).buffer(max(s['radio'],s['radioV']*.85)*dist(np.array(d['matrix'][:3]))+.02)
  elif 'tipo'in d:g=casa(d)
  else:g=exterior(d)
  areas.append(g);ids.append(d['id'])
 t=sh.STRtree(areas);salida=[]
 for amb,n,v in rutas():
  i=t.nearest(v);dis=t.geometries[i].distance(v)
  salida.append(dict(grupo=amb,ref=n,distancia=round(dis,3),id=ids[i]))
 print('Más cercanas',sorted(salida,key=lambda r:r['distancia'])[:4],flush=True)
 total=collections.Counter(o['grupo']for o in salida)
 assert total==dict(oficio=27,mercado=27,piloto=2) and min(v['distancia']for v in salida)>.90
 save(E/'continuidad.json',dict(mundo=m['mundo'],mapa=m['mapa'],anteriores=salida,recuento=total))
if __name__=='__main__':verificar(sys.argv[1])
