from comun import *
import csv
O=O/'Baltic-Final'
O.mkdir(exist_ok=True)
assert O.resolve()==O and not O.is_junction()
carpeta=Path('E:/DayZ-Baltic-Archive/entregas/2026-12-17')
def leer_csv(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig')),delimiter=';'))
def tabla(rows):
 f=io.StringIO(newline='')
 w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';',lineterminator='\r\n')
 w.writeheader();w.writerows(rows)
 return f.getvalue().encode('utf-8-sig')
def paquete(f,lista,tag):
 buf=io.BytesIO()
 pins={n:code(b)for n,b in lista.items()}
 with zipfile.ZipFile(buf,'w',allowZip64=True)as z:
  for n,b in list(lista.items())+[('sha256.json',enc(dict(mapa=tag,contenido=pins)))]:
   assert Path(n).as_posix()==n and '..'not in n and not n.startswith('/')
   i=zipfile.ZipInfo(n,(2026,12,17,0,0,0))
   i.compress_type=zipfile.ZIP_STORED if n.endswith(('.jpg','.webp','.png','.npz'))else zipfile.ZIP_DEFLATED
   z.writestr(i,b)
 with zipfile.ZipFile(buf)as z:
  reg=json.loads(z.read('sha256.json'));assert reg['mapa']==tag and reg['contenido']==pins
  assert z.namelist()==list(pins)+['sha256.json']
  for n,h in pins.items():assert code(z.read(n))==h
 put(f,buf.getvalue())
 assert sha(f)==code(buf.getvalue())
 print(f.name,len(lista),f.stat().st_size,sha(f),flush=True)
def plano(root,pin):
 p=root/'plano'
 elementos={u.name:u.read_bytes()for u in sorted(p.iterdir())if u.name[0:2].isdigit()}
 assert len(elementos)==8
 a,b,c,d,geo,datos,e,ent=elementos
 locales=json.loads(elementos[datos]);shp=json.loads(elementos[geo]);centros=leer_csv(elementos[a])
 assert locales['mapa']==pin and len(centros)==74
 puntos={i['id']:i for i in locales['propuestas']};assert len(puntos)==74
 for u in centros:
  l=puntos[u['id']];assert l['nombre']==u['nombre']and u['opcion']=='A'
  assert l['p']==[float(u[k].replace(',','.'))for k in ('x','z')]
 assert all(len(leer_csv(elementos[n]))==cnt for n,cnt in [(b,222),(c,14),(e,16),(ent,222)])
 assert len(shp['features'])==len({r['id'] for r in shp['features']})==370
 lleg=defaultdict(list)
 for u in leer_csv(elementos[d]):
  assert int(u['punto'])==len(lleg[u['id']])+1
  lleg[u['id']].append([float(u[k].replace(',','.'))for k in ('x','z')])
 assert lleg=={k:v['p'][::-1]for k,v in locales['llegadas'].items()}
 elementos['09-Red-local.json']=(root/'lineas.json').read_bytes()
 elementos['10-Carta.webp']=(root/'carta.webp').read_bytes()
 assert Image.open(io.BytesIO(elementos['10-Carta.webp'])).size==(3072,3072)
 from distribucion import mundo,coma
 recibo=read(E/'bajadas.json')
 assert recibo['wrp']==locales['mundo']
 local=recibo['puntos'];assert len(local)==6
 desembarco=[];mapa=[]
 for id,f in local.items():
  assert puntos[id]['p']==f['referencia']==f['plano'][0] and f['opcion']=='A'
  camino=f['plano']+[f['agua']]
  assert abs(sh.length(sh.LineString(camino))-f['distancia'])<.0055
  assert abs(sh.length(sh.LineString([f['agua'],f['fin']]))-20.)<1.e-6
  dato=dict(id=id,nombre=f['nombre'],masa=f['masa'],opcion='A',metros_a_pie=f['distancia'],cota_agua_m=f['nivel'],orilla_x=round(f['agua'][0],3),orilla_z=round(f['agua'][1],3),
     ultima_fraccion_m=f['largo_costa'],pendiente_previa_pct=f['pendiente'],pendiente_final_pct=f['inclinacion'],desnivel_m=f['desnivel'],
     minimo_4_a_20_m=f['a4'],minimo_12_a_20_m=f['a12'],ancho_m=2.8,**{'profundidad_'+str(j)+'m':h for j,h in enumerate(f['calado'])},mapa=pin)
  desembarco.append({k:coma(u)for k,u in dato.items()})
  for capa,pts in [('A pie',camino),('Fondo',[f['agua'],f['fin']])]:
   mapa.append(dict(type='Feature',id=id+('.pie'if capa=='A pie'else'.fondo'),geometry=dict(type='LineString',coordinates=[mundo(x)for x in pts]),properties=dict(capa=capa,id=id,masa=f['masa'],nombre=f['nombre'],opcion='A')))
 elementos['11-Orillas.csv']=tabla(desembarco)
 elementos['12-Orillas.geojson']=enc(dict(type='FeatureCollection',name='Baltic · llegadas al agua',features=mapa,attribution=shp['attribution']))
 elementos['13-Orillas-local.json']=enc(dict(mapa=pin,**recibo))
 assert len(json.loads(elementos['12-Orillas.geojson'])['features'])==12 and len(leer_csv(elementos['11-Orillas.csv']))==6
 elementos['LEEME.md']=(Path(__file__).parent/'guia-plano.md').read_bytes()+('\n\n## Llegadas al agua\n\nEn el atlas, el filtro «Llegadas al agua» reúne seis propuestas para la opción A. El CSV 11 mide el recorrido al borde de la masa indicada y el fondo bajo el eje cada metro. El GeoJSON 12 distingue los itinerarios a pie y los perfiles que se adentran en el agua. El JSON 13 conserva las coordenadas del juego. En P09 y P26 el agua más próxima al centro de referencia pertenece a otra lámina. La ruta apunta al golfo y al Ilmen, respectivamente. En el Ládoga el fondo somero aconseja un varadero en seco. No hay pantalanes construidos.\n\n'+recibo['metodo']+'\n').encode()+('\n\nLas dos visitas al litoral actualizan la carta de terreno y las dos orillas de Nezhnovo y Kingisepp. Se mantienen los 74 lugares y sus opciones del atlas 60e57013. El nuevo atlas abre sus selecciones guardadas. Si exportas de nuevo, tu selección llevará la identificación del nuevo paquete. Las fichas comparan además la vegetación de cada opción en 128 m a la redonda.\n').encode()
 paquete(O/'Baltic-Plan.zip',elementos,pin)
def album(root,orden,pin):
 base=root/('visor-'+orden);filas=read(base/'lista.json')
 p=read(base/'final.json')
 assert p['local']==222 and p['caminos']==14 and p['csv']==74 and not p['incidencias'] and p['sectores']==16 and len(filas)==p['fotos']
 assert p['archivo']==sha(base/'Baltic-Atlas.html')
 rutas={}
 for k in orden:
  arch=read(D/('visita'+k)/'imagenes-locales.json')
  meta=read(D/(k+'1')/(pack+'.json'))
  for site,v in arch.items():rutas[site,meta['mapa']]=Path(v)
 elementos={};ref=set();reg=[]
 for t in filas:
  id,m=t['id'],t['paquete']
  f=rutas.pop((id,m));b=f.read_bytes();assert code(b)==t['sha'] and f.name==t['original']
  archivo=('01-Ultima-por-punto'if id not in ref else '02-Anteriores')+'/'+t['archivo']
  ref.add(id);elementos[archivo]=b
  reg.append(dict(ruta=archivo,ultima_del_punto=archivo.startswith('01-'),version_final=m==pin,**t))
 assert not rutas and len(reg)==len(elementos)==len(filas) and len(ref)==34
 assert {t['sector']for t in filas}==set(range(1,17))
 elementos['Fotos.csv']=tabla(reg);elementos['Fotos.json']=enc(reg)
 elementos['LEEME.md']=('# Baltic · Fotos sin retoque\n\nLa carpeta 01 reúne la toma más reciente desde cada ángulo. La carpeta 02 contiene las anteriores. Todas son capturas originales del cliente en el portátil, a 1.600 × 900. Las columnas ultima_del_punto y version_final distinguen encuadre y paquete. Solo las fotos con el prefijo '+pin[:8]+' de versión corresponden al ZIP final. El resto documenta las iteraciones de esta serie.\n\nFotos.json conserva el nombre original, la versión, la posición medida del jugador y el objetivo de cada cámara en coordenadas locales. El atlas muestra estas mismas fotos y permite ampliarlas y compararlas.\n').encode()
 paquete(O/'Baltic-Fotos.zip',elementos,pin)
 put(O/'Baltic-Atlas.html',(base/'Baltic-Atlas.html').read_bytes())
 assert sha(O/'Baltic-Atlas.html')==p['archivo']
 print('Fotos por visita',Counter(t['version']for t in reg),'finales',[t['id']for t in reg if t['version_final']],flush=True)
 save(E/'atlas_O.json',p);save(E/'capturas_O.json',reg)
if __name__=='__main__':
 root=D/sys.argv[1]
 meta=read(root/(pack+'.json'))
 if 'plan'in sys.argv:plano(root,meta['mapa'])
 if 'fotos'in sys.argv:album(root,sys.argv[2],meta['mapa'])
