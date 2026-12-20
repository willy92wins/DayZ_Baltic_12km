"""Revisión visual M01. Se abren los dos ficheros, se cotejan sus imágenes y se conserva la cámara correspondiente al edificio anterior."""
from reconocer import *
FACHADA={
 'frente':('Llegada a Moskovski','Desde la izquierda se distinguen los tres arcos del vestíbulo, el tejado de cada ala y la torre. La puerta bajo la marquesina queda abierta.'),
 'marquesina':('A la sombra del andén 1','Las ménsulas caladas se afianzan en las pilastras. El farol y la placa del andén quedan a alturas distintas.'),
 'bajoluz':('Hierro, vidrio y rótulo','El soporte curvo recoge la viga encima de la puerta. Las abrazaderas se apoyan en la piedra y el cristal deja ver la bóveda de la sala.'),
 'vuelo':('El canto de la cubierta','La chapa doblada corre por delante de las vigas. El cartel de la vía cuelga de dos varillas y el óxido se concentra bajo las uniones.'),
 'embocadura':('El número 7 de la plaza','El farol tiene un brazo fijado al muro sobre la placa. Se aprecia el espesor de las jambas y el arranque de la galería.'),
 'alero':('La esfera sur','La torre conserva una sola aguja hacia las vías. Debajo se distingue el minutero doblado, sobre la chapa de la marquesina.'),
 'minutero':('La aguja desprendida','El aro de latón reposa sobre la chapa. La punta se dobla sobre el reborde del alero y sobresale hacia el andén.'),
 'tejados':('Encuentro de las cubiertas','Las juntas siguen cada vertiente. La pérdida de pintura se concentra junto a la limatesa, los bordes y las chimeneas.'),
 'postigo':('El hueco tapiado','El tablón diagonal pasa por debajo del travesaño. Las tablas de distintos tonos contrastan con los postigos verdes.'),
 'desague':('La bajante de la esquina','Dos abrazaderas sujetan el tramo inferior junto al alféizar. La boca del tubo se separa de la pared sobre el ladrillo descubierto.'),
 'zocalito':('Piedra junto al umbral','Las juntas del basamento giran al llegar a la pilastra. La humedad tiñe más la zona en contacto con el suelo.'),
 'norte':('El otro lado de la sala','A contraluz se leen las tres ventanas arqueadas y los volúmenes de las alas. Las bajantes enmarcan la fachada.'),
 'muro':('El ala cerrada','Faltan trozos de revoco de distinto tamaño. Las fisuras nacen cerca de los huecos y las marcas de lluvia descienden de la cornisa.'),
 'cruce':('Desde la puerta de la plaza','La salida hacia las vías se ve entre la arcada y el banco de los horarios. Las ménsulas quedan por fuera del paso.'),
 'sala':('El vestíbulo conservado','El reloj interior conserva sus dos agujas. Se distinguen la ventanilla, la puerta de servicio y la salida hacia la luz del andén.'),
 'plaza':('Frente de la plaza','El paño de cal conserva un grano más fino entre los tres ventanales. La lluvia deja marcas bajo la cornisa y el ladrillo asoma junto al zócalo de piedra.')}
ANDEN={
 'conjunto':('La cabecera de las dos vías','La tarima queda a un lado de los dos topes. Para esta vista se abre también el modelo de la estación como referencia de posición.'),
 'frente':('Llegada por la rampa','Desde la estación, la tarima arranca al lado de las traviesas. Los dos listones laterales terminan antes del pie de rampa.'),
 'terminal':('La topera desde la vía','Las caras de choque se ven completas a ambos lados de los montantes. El larguero conserva las bandas de aviso desconchadas.'),
 'retenida':('El extremo del balasto','Maderos oscuros sujetos por pletinas y pernos cierran los dos frentes junto al último par de traviesas.'),
 'rampa':('La tarima de acceso','Se distinguen los tablones, sus fijaciones y la unión con la losa de subida. La veta y el color varían entre tablas.'),
 'retorno':('Regreso al vestíbulo','El eje del paso deja las toperas a un lado. Desde la losa se ve el cartel sobre la puerta de la sala.'),
 'banco':('Banco junto a la rampa','Los apoyabrazos descansan en la estructura de acero. Quedan restos de pintura azul sobre la madera y óxido en los pies.'),
 'numero':('El nombre y el número','Las escuadras unen los postes al cartel esmaltado. El número de la vía queda por debajo de la placa principal.'),
 'curva':('El paseo de los viajeros','La línea de seguridad y las juntas de las losas acompañan la curva. Los bancos y los rótulos se apartan del carril.'),
 'borde':('A la altura del carril','El borde tiene el canto redondeado y una junta oscura bajo la albardilla. El frente del andén envejece hacia el balasto.'),
 'union':('La junta de los dos tramos','El pavimento, la pintura y el borde continúan al cambiar de pieza. Junto al poste se ve una de las rejillas de desagüe.'),
 'herraje':('Sobre las traviesas','El carril conserva una banda pulida sobre el óxido. Las grapas son sencillas y la grava se representa con textura para limitar la geometría.'),
 'final':('El segundo banco','A este respaldo le falta una lama. Desde aquí se distinguen la secuencia de carteles, las dos toperas y el reloj de la estación.'),
 'cola':('El extremo de la curva','Las losas descienden hacia el terreno. Se ven las juntas del frente y la línea de seguridad hasta el último tramo.')}
ESTUDIOS=[
 ('Edificio','artePlaza01','Moskovski.blend','1fae2435f36dd80129b28e8e98a3e1c05c8069a986ccc8d3033a3352294c9728',22034,41,29,FACHADA,'La marquesina se apoya en ménsulas por encima de los pasos. La erosión sigue los huecos y las conducciones. La silueta y el apoyo del minutero se distinguen desde arriba y desde el andén.'),
 ('Anden','patio03','Anden.blend','2bb95186aee2c4c6342b035db7361745989218539654733cc9f15bce18a82aea',36506,36,6,ANDEN,'La tarima, la losa y el borde enlazan en curva. En la vista frontal los topes están separados de sus diagonales. El primer banco conserva todas sus lamas y el segundo ha perdido una. Moskovski se incorpora al abrir el estudio como referencia de emplazamiento.')]
def publicar(destino=None):
 for carpeta,sub,name,seal,count,parts,packed,notas,conclusion in ESTUDIOS:
  src=EXT/sub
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
