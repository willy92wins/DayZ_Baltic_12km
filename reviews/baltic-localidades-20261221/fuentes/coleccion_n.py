"""Atlas y encargos transportables. Se puede descomprimir y leer sin red en cualquier equipo."""
from fichas_n import *
from html.parser import HTMLParser
from urllib.parse import urlsplit
class Links(HTMLParser):
 def __init__(self):
  super().__init__()
  self.links=[];self.ids=set()
 def handle_starttag(self,tag,attrs):
  parts=dict(attrs)
  if parts.get('id'):
   value=parts['id'];assert value not in self.ids,value
   self.ids.add(value)
  for n in ('href','src','poster'):
   url=parts.get(n)
   if url and not url.startswith('data:'):self.links.append(url)
def comprobar(a,lugares,fotos):
 hojas={};n=0
 for h in a:
  if h.endswith('.html'):
   hoja=Links();hoja.feed(a[h].decode('utf-8-sig'));hoja.close()
   hojas[h]=hoja
 for h,hoja in hojas.items():
  for link in hoja.links:
   if link=='https://www.openstreetmap.org/copyright':continue
   u=urlsplit(link)
   assert not (u.scheme or u.netloc or u.query),link
   p=u.path or h
   assert p in a,(h,link)
   if u.fragment:
    if p=='Mapa.html':assert u.fragment in lugares
    elif p=='Galeria.html' and u.fragment!='busca':
     sector,_,vista=u.fragment.rpartition('-')
     assert vista in fotos and u.fragment in (vista,fotos[vista]['sector']+'-'+vista)
     if sector:assert sector in lugares and sum(f['sector']==sector for f in fotos.values())>1
    elif p=='Orilla3D.html':
     assert u.fragment in fotos and re.fullmatch('V7[4-8]',u.fragment)
     assert ('"id":"'+u.fragment+'"').encode()in a[p]
    elif p in ('Taller.html','Plantillas.html'):assert u.fragment in lugares and u.fragment in json.loads(a['Perfiles.json'])['solares']
    elif p=='Umbrales.html':assert u.fragment in lugares and u.fragment in json.loads(a['Umbrales.json'])['guias']
    elif p in ('Encaje.html','Entornos.html'):assert u.fragment in lugares and u.fragment in json.loads(a['Perfiles.json'])['solares']
    else:assert u.fragment in hojas[p].ids,(h,u.fragment)
   n+=1
 return n
def juntas(raiz,m,visita):
 c=read(raiz/'Censo.json')
 assert c['mapa']==m['mapa'] and c['mundo']==m['mundo']
 a={s:(raiz/s).read_bytes() for s in ('Mapa.html','Censo.csv','Censo.json','Orilla.html','Orilla3D.html','Entornos.html','Encaje.html','Perfiles.json')}
 assert code(a['Mapa.html'])==c['plano']and code(a['Censo.csv'])==c['tabla'] and code(a['Orilla.html'])==c['orilla']
 assert code(a['Orilla3D.html'])==c['relieve'] and c['mundo'].encode()in a['Orilla3D.html']and m['archivos']['baltic_water_v30.pbo'].encode()in a['Orilla3D.html']
 assert code(a['Entornos.html'])==c['entornos']and c['mundo'].encode() in a['Entornos.html']
 assert code(a['Encaje.html'])==c['encaje']and code(a['Perfiles.json'])==c['perfiles']
 info=read(raiz/'Umbrales.json')
 assert info['mundo']==m['mundo']and info['alturas']==m['terreno']['alturas']
 assert c['umbrales']==sha(raiz/'Umbrales-Baltic.zip')and len(info['guias'])==14
 with zipfile.ZipFile(raiz/'Umbrales-Baltic.zip')as s:
  assert len(s.namelist())==17 and s.testzip()==None
  for f in s.namelist():
   assert f not in a and s.read(f)==(raiz/f).read_bytes()
   a[f]=s.read(f)
  for id,d in info['guias'].items():
   assert d['guia']==code(a[d['ruta']])and d['solar']==read(raiz/'Perfiles.json')['solares'][id]['guia']
 a['Taller.html']=(raiz/'Taller.html').read_bytes()
 assert code(a['Taller.html'])==c['taller']=='1d677c66cad3f144bd125c20731857d4a8d14c277062eae48a2b1ebacce0ed75'
 a['Plantillas.html']=(raiz/'Plantillas.html').read_bytes()
 assert code(a['Plantillas.html'])==c['plantillas']=='ad92841429073018f60eda2729bdf45d4c49ddc946bb07236d072eef74aaef3e'
 datos=read(OUT/'Encargos.json');tabla=leer_fichas()
 assert datos['kit']['Encargos-Baltic.zip']==sha(OUT/'Encargos-Baltic.zip')
 with zipfile.ZipFile(OUT/'Encargos-Baltic.zip')as z:
  for f in z.namelist():
   if f!='Pendientes.html':assert code(z.read(f))==datos['kit'][f]
   a[f]=z.read(f)
 z0=ANT/'Encargos-Baltic.zip'
 assert sha(z0)==M['archivos_fuente'][z0.name]
 with zipfile.ZipFile(z0)as z:
  for k in VIEJOS:
   for s in ['Solar.obj','Solar.mtl','Solar.json','Encargo.md']:
    f,=[v for v in z.namelist()if v.endswith(k+'/'+s)]
    a['En-curso/'+k+'/'+s]=z.read(f)
    assert (raiz/'En-curso'/k/s).read_bytes()==z.read(f)
 mark=a['Pendientes.html'].decode('utf8')
 for k in VIEJOS:
  literal='<b>'+tabla[k]['nombre']+'</b>'
  assert mark.count(literal)==1,k
  mark=mark.replace(literal,literal+'<a href="Taller.html#'+k+'">Taller 3D y ZIP</a><a href="Plantillas.html#'+k+'">Plantilla de Blender</a><a href="Entornos.html#'+k+'">Ver el barrio en 3D</a><a href="En-curso/'+k+'/Encargo.md">Ficha en curso ↗</a><a href="Encaje.html#'+k+'">Perfiles de terreno</a>')
 mark=mark.replace('<a href="Pendientes.csv"', '<a class="principal" href="Mapa.html">Mapa general ↗</a><a href="Pendientes.csv"',1)
 for k in NUEVOS:
  tag='href="Solares/'+k+'/Plano.png">Plano</a>'
  assert mark.count(tag)==1
  mark=mark.replace(tag,tag+'<a href="Taller.html#'+k+'">Taller 3D y ZIP</a><a href="Plantillas.html#'+k+'">Plantilla de Blender</a><a href="Entornos.html#'+k+'">Ver el barrio en 3D</a><a href="Mapa.html#'+k+'">Situar en el mapa</a><a href="Encaje.html#'+k+'">Perfiles de terreno</a>')
 a['Pendientes.html']=mark.encode('utf8')
 fotos={}
 if visita:
  fo=read(raiz/'Fotografias.json');fotos=fo['fotos']
  assert fo['mapa']==c['mapa']and fo['mundo']==c['mundo']and fo['galeria']==sha(raiz/'Galeria.html')
  for name in ['Fotografias.json','Galeria.html']:a[name]=(raiz/name).read_bytes()
  for v in fotos.values():
   for name,h in [(v['ruta'],v['sha256'])]+([(v['antes'],v['sha_antes'])]if 'antes'in v else []):
    assert re.fullmatch('(Fotos|Antes)/V[0-9][0-9][.]jpg',name) and sha(raiz/name)==h
    a[name]=(raiz/name).read_bytes()
 hilos=set();lugares=set()
 for x in c['lugares']:
  lugares.add(x['id'])
  if x['enc']:lugares.add(x['enc'])
  for link in (x.get('foto'),x.get('plano')):
   if not link:continue
   assert re.fullmatch(r'(Archivo|Planos|Fotos)/(L\d{4}|P\d\d|V\d\d)[.](jpg|svg)',link),link
   if link not in a:
    a[link]=(raiz/link).read_bytes()
  for p in x['vistas']:
   key=p['id']
   assert key not in hilos and fotos[key]['sector']==x['id']
   hilos.add(key)
   assert p['ruta']==fotos[key]['ruta'] and p['ruta']in a and p['titulo']==fotos[key]['texto']
  if x['enc']:
   assert x['enc'] in tabla and x['pieza']==tabla[x['enc']]['nombre']
 assert len(c['lugares'])==74 and len(lugares)==88 and hilos==set(fotos)
 assert sum(f.startswith('Planos/')for f in a)==61 and sum(f.startswith('Archivo/')for f in a)==7
 titulo='BALTIC    /    ATLAS DE CAMPO   ·   '+m['mapa'][:8]
 notas=[titulo,'','Extraer la carpeta completa y abrir Mapa.html. No se requiere conexión.','El mapa reúne 47 localidades y 27 destinos. Cada zona intervenida permite abrir su plano local en otra pestaña. Usar el buscador por nombre, código o sector. Las siete imágenes rotuladas como Archivo corresponden a revisiones previas.','','Pendientes.html reúne los once encargos nuevos. Las piezas de los tres edificios que ya se están haciendo están en En-curso. Los OBJ de las fichas reproducen suelo y pasos, son referencias para el modelado. Los planos a escala de calle están en Planos. Las flechas numeradas indican la dirección de la cámara.','']
 notas+=['Entornos.html muestra los catorce emplazamientos en su barrio. Elige un acceso o gira la maqueta. Desactiva Volumen para ver el solar tal como está en el mapa. Las formas y los colores son orientativos. Requiere WebGL 2.','']
 notas+=['Taller.html funciona también por separado. Gira los 14 solares y descarga el ZIP de cada encargo con el terreno y sus dos accesos.','']
 notas+=['Plantillas.html abre 56 vistas y permite descargar la plantilla de Blender o el encargo completo de cada solar. Las plantillas son guías para modelar. Los edificios singulares todavía no están colocados.','']
 notas+=['Encaje.html permite recorrer en sección los cuatro lados de cada solar, consultar sus 28 pasos y descargar las guías de los catorce modelos.','']
 notas+=['Umbrales.html muestra las transiciones de cada puerta y la rodadura de la báscula de grano. Las 14 guías OBJ de Uniones usan el mismo origen que cada Solar.obj. Excluir estas guías de la exportación del modelo.','']
 notas+=['Orilla.html compara el Orédezh en Síverski antes y después de unir las seis interrupciones. Selecciona una de las cinco zonas. En el recodo, la sección 6 sigue el fondo a lo largo de 42 m. Orilla3D.html permite girar la cámara, bajar a la orilla y comparar terreno, grava y agua con el relieve original. Este visor local requiere WebGL 2.','']
 if visita:notas+=['Galeria.html contiene las '+str(len(fotos))+' vistas del cliente, con la versión de cada una y acceso al archivo JPG. Desde el mapa, las flechas recorren las fotos del lugar elegido. Para recuperar el conjunto, cerrar la foto y limpiar la búsqueda.','']
 else:notas+=['Esta edición del atlas se ha obtenido del terreno compilado. Las cámaras todavía están pendientes de visita.','']
 notas+=['No se ha regenerado la malla de navegación. La capital y el metro quedan para diseño conjunto.','']
 a['LEEME.txt']=('\r\n'.join(notas)).encode('utf-8-sig')
 links=comprobar(a,lugares,fotos)
 return a,links
def crear(caja,web,modo):
 assert modo in ('campo','planos')
 raiz=OUT if web=='publico'else T/web
 m=read(T/caja/MAN)
 a,n=juntas(raiz,m,modo=='campo')
 zipname='Baltic-Atlas.zip' if web=='publico'else 'Atlas-'+m['mapa'][:8]+'.zip'
 path=(T/caja if web=='publico'else T/web)/zipname
 h=empaquetar_archivos(path,a)
 assert re.fullmatch(r'(Baltic-Atlas|Atlas-[0-9a-f]{8})[.]zip',zipname)
 outdata(OUT/zipname,path.read_bytes());assert sha(OUT/zipname)==h
 acta=dict(mapa=m['mapa'],mundo=m['mundo'],fichero=zipname,sha256=h,bytes=path.stat().st_size,enlaces=n,archivos=len(a),fotos=sum(f.startswith('Fotos/')for f in a))
 save((E if web=='publico' else T/web)/'atlas.json',acta)
 print(acta)
if __name__=='__main__':crear(*sys.argv[1:])
