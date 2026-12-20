"""Vistas originales de la escena reabierta, con dictamen por encuadre."""
from base_m01 import *
NOTAS={
 'vano':'La piedra cubre todo el espesor de muro sobre el marco. Se aprecian el interior del hueco y el borde exterior a través del cristal.',
 'umbral_oeste':'Una banda de piedra une las dos jambas por debajo de la señal de salida. El borde exterior forma un pequeño escalón.',
 'paso':'El techo del paso se ve entre las molduras de las dos salas. El revoco continúa a ambos lados hasta el encuentro con el marco.',
 'sala':'La luz incide sobre el recorrido de terrazo y el banco de los horarios. Las pilastras reciben los arcos. El reloj queda suspendido entre las dos lámparas.',
 'plazadentro':'La entrada de la plaza conserva la diagonal hacia la sala. El friso de los paños bajos continúa por los huecos de la galería.',
 'andendentro':'Vista de regreso desde el andén. Se lee el paso bajo el arco, con el equipaje junto a los asientos, fuera del eje de paso.',
 'boveda':'Los nervios de la bóveda se apoyan en la cornisa. La placa de los dos tirantes del reloj está centrada en el rosetón. Las lámparas tienen una silueta curva.',
 'dintel':'El arco de la galería enlaza las jambas con las impostas sin atravesar el relieve de la cornisa.',
 'mostrador':'El marco de latón dibuja una abertura continua hasta el mostrador. La celosía termina a ambos lados y se ven los cajones del archivo a través del hueco.',
 'boleto':'La bandeja, el billete y el registro ocupan planos distintos. El libro queda detrás de la reja y separado del montante de la ventanilla.',
 'lateral':'Los paños de la taquilla cambian de dirección en las esquinas. Los listones enmarcan la reja y los documentos quedan detrás del mostrador.',
 'archivo':'La puerta de servicio tiene cuarterones, herrajes y dos tablas superpuestas. Las molduras dan espesor al marco del panel contiguo.',
 'espera':'El banco y la maleta quedan al pie del ventanal. Se distinguen las lamas y los apoyabrazos curvos.',
 'maleta':'Las tapas de cuero tienen esquinas redondeadas. Se leen los cierres, el asa y la etiqueta hacia Tosno.',
 'zocalo':'La pintura se pierde principalmente bajo los alféizares. La válvula y los tubos del radiador sobresalen de las aletas y del zócalo de madera.',
 'mosaico':'La cenefa acompaña el umbral. El damero conserva juntas y fragmentos irregulares en los cantos junto a la piedra del andén.'}
def publicar(art=None):
 q=T/'acabado04'
 p=OUT/'definitivo'
 p.mkdir(exist_ok=True,parents=True)
 def copy(name):
  src=q/name;dst=p/name
  put(dst,src.read_bytes())
  assert sha(dst)==sha(src)
  return dict(path=name,sha256=sha(dst))
 a=q/'Moskovski.blend' if art is None else Path(art)
 data=read(q/'inspection.json')
 assert data['saved_file_sha256']==sha(a)=='a8b6b8d3f65be6f22efdb4d0bc382cf7764a134453797320c03ae57488c405f2'
 assert data['evaluated_triangles']==21364 and data['geometry_objects']==40
 assert not data['dirty'] and not data['budget_uncertainties']
 im=[x for k,x in data.items() if isinstance(x,list) and x and isinstance(x[0],dict) and 'packed' in x[0]]
 assert len(im)==1 and len(im[0])==23 and all(x['packed'] for x in im[0])
 views=[]
 for key,n in NOTAS.items():
  b=read(q/(key+'.json'))
  assert b['sha256']==sha(q/(key+'.png')) and b['artifact_sha256']==sha(a)
  views.append({**b,**copy(key+'.png'),'inspected':True,'observation':n})
 doc=dict(schema_version=1,stage='delivery',artifact=dict(path=str(a),sha256=sha(a)),target=dict(scene=data['scene'],collection=data['collection']),inspection=copy('inspection.json'),required_views=list(NOTAS),views=views,visual_assessment=dict(status='accepted',reviewer='Codex · revisión visual de la escena reabierta',reason='Desde los accesos se distinguen la sala y sus apoyos. Los acabados responden al roce de personas y a la humedad junto a los huecos. Los detalles del mostrador, los asientos y la calefacción tienen volumen. El fondo neutro exterior y la luz de estudio corresponden a Blender. La prueba en el motor se documenta por separado.'),open_defects=[])
 print('Imágenes empaquetadas',len(im[0]),'vistas',len(views))
 if art:save(p/'revision.json',doc)
 else:save(p/'estudio.json',doc)
if __name__=='__main__':publicar(*sys.argv[1:])
