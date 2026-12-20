"""Acta del modelo editado y sus cámaras, con la estación y el andén como referencia de montaje."""
from arrabal import *
VISTAS={
 'aereo':('De la calle a las vías','La calle gira por el lateral oeste y el suelo de la plaza se estrecha al llegar al andén. Un alcorque redondo y un jardín ovalado enmarcan la entrada.'),
 'frente':('Ante la marquesina','La cenefa gastada centra la puerta. Las farolas y los bancos quedan a los lados, sin ocupar la salida.'),
 'acceso':('Calle del número 7','El adoquín llega al umbral de piedra. El buzón queda junto a la ventana y la entrada conserva su anchura.'),
 'estafeta':('El último correo','Se distinguen la bocina, las dos recogidas y los herrajes de la portezuela. El óxido se concentra bajo el vierteaguas y junto a los remaches.'),
 'lamparas':('Hierro y opalina','Los dos brazos se encuentran en el pie. Las dos varillas recorren el exterior de los globos de cristal.'),
 'indica':('Salida a la ciudad','La flecha y las letras se leen a pesar de las lagunas del esmalte. La señal queda al margen del camino.'),
 'madera':('Entre piedra y madera','Una chapa fijada con pernos sigue el leve quiebro del primer tablón y cubre la cuña junto al balasto.'),
 'silla':('A la espera','Los apoyos bajo los listones tocan la piedra. Quedan rastros de pintura verde y óxido en la papelera y el pie de hierro.'),
 'ovale':('Jardín del ala cerrada','El bordillo está hecho por piezas a distintas alturas. Se ven las hierbas y el respaldo roto del primer banco.'),
 'equipaje':('Un bulto sin recoger','El fleje pasa sobre la tapa, las ruedas tienen su propio eje y la placa de equipaje se puede leer.')}
ESTUDIOS=[('Estudio','arte03','Plaza.blend','9e58572a0233fa540f3d8c0b0b97d1bed8f5806faaec247b5a54d2c0a658b3ab',21401,23,7,VISTAS,'En este estudio solo se ha modelado el entorno nuevo. Se abre con el edificio y las vías como referencias. El terreno gris sigue las cotas del mapa. La vegetación de catálogo, el barrio y las texturas del terreno se revisan dentro de DayZ.')]
def publicar(destino=None):
 for carpeta,sub,name,seal,count,parts,packed,notas,conclusion in ESTUDIOS:
  src=Z/sub
  p=OUT/carpeta
  p.mkdir(exist_ok=True,parents=True)
  def copy(n):
   bs=(src/n).read_bytes()
   put(p/n,bs)
   assert sha(p/n)==code(bs)
   return dict(path=n,sha256=code(bs))
  a=(Path(destino) if destino else src)/name
  data=read(src/'inspection.json')
  assert data['saved_file_sha256']==sha(a)==seal and not data['dirty'] and not data['budget_uncertainties']
  assert (data['evaluated_triangles'],data['geometry_objects'])==(count,parts)
  im=[x for k,x in data.items() if isinstance(x,list) and x and isinstance(x[0],dict) and 'packed' in x[0]]
  assert len(im)==1 and len(im[0])==packed and all(x['packed'] for x in im[0])
  views=[]
  assert {x.stem for x in src.glob('*.png')}==set(notas)
  for key,(title,n) in notas.items():
   b=read(src/(key+'.json'))
   file=copy(key+'.png')
   assert b['sha256']==file['sha256'] and b['artifact_sha256']==seal and b['camera']==b['id']==key
   views.append({**b,**file,'inspected':True,'observation':n})
  doc=dict(schema_version=1,stage='delivery',artifact=dict(path=str(a),sha256=seal),target=dict(scene=data['scene'],collection=data['collection']),inspection=copy('inspection.json'),required_views=list(notas),views=views,visual_assessment=dict(status='accepted',reviewer='Codex · inspección visual tras reabrir el modelo',reason=conclusion+' La luz y el fondo de estudio se comparan por separado con DayZ.'),open_defects=[])
  save(p/('revision.json'if destino else 'estudio.json'),doc)
  print(name,len(views),'vistas',packed,'imágenes internas',seal[:12],flush=True)
if __name__=='__main__':publicar(*sys.argv[1:])
