"""Vistas originales de la escena reabierta, con dictamen por encuadre."""
from base_m01 import *
NOTAS={
 'frente':'Los tres arcos, el rótulo y dos esferas completas se distinguen sobre la marquesina. Ningún apoyo cae en el vano de entrada.',
 'plaza':'Se ve el paso en el lateral del quiosco. La rampa remata en la solera y la luz se filtra hasta el panel del fondo.',
 'cruce':'Desde la jamba oeste se ven el arco y la puerta a las vías. La taquilla queda fuera de la diagonal.',
 'sala':'El reloj interior queda centrado entre lámparas. La taquilla, la zona de servicio cerrada y el banco de los horarios permiten leer el uso del espacio.',
 'taquilla':'La ventanilla corta la celosía, la madera mantiene veta y la puerta contigua está clausurada con dos tablas.',
 'inverso':'El indicador hacia la ciudad se repite en los dos dinteles. La maleta y el radiador quedan en el perímetro, separados del paso.',
 'marquesina':'La ménsula parte del muro, los faroles quedan por debajo y el número de la vía cuelga de dos tirantes. Solera enrasada con el damero.',
 'alero':'La esfera sur y la pieza caída se ven en el mismo encuadre. El rótulo queda completo.',
 'minutero':'El casquillo hueco y el contrapeso descansan sobre la chapa. La punta doblada se asoma por el alero.',
 'huella':'En el centro de la esfera se distingue el cabo del eje. La secundaria conserva sus dos agujas.',
 'torre':'La esfera oeste conserva el minutero. En la del andén queda la aguja corta y el eje desnudo.',
 'norte':'Ala auxiliar con ventanas cegadas y bajante sobre el zócalo. El peto oculta parte de la esfera trasera desde este ángulo bajo.',
 'planta':'Las limatesas cierran las dos alas, la torre queda entre pretiles y la chapa de la marquesina deja vista una banda del pavimento.'}
def publicar(art=None):
 q=T/'edicion03'
 p=OUT/'definitivo'
 p.mkdir(exist_ok=True,parents=True)
 def copy(name):
  src=q/name;dst=p/name
  put(dst,src.read_bytes())
  assert sha(dst)==sha(src)
  return dict(path=name,sha256=sha(dst))
 a=q/'Moskovski.blend' if art is None else Path(art)
 data=read(q/'inspection.json')
 assert data['saved_file_sha256']==sha(a)=='873f7289e2afb156a1d5d6babec68ddcb5c2305ab23142350a74a7e128bd94c8'
 assert data['evaluated_triangles']==19237 and data['geometry_objects']==36
 assert not data['dirty'] and not data['budget_uncertainties']
 im=[x for k,x in data.items() if isinstance(x,list) and x and isinstance(x[0],dict) and 'packed' in x[0]]
 assert len(im)==1 and len(im[0])>=20 and all(x['packed'] for x in im[0])
 views=[]
 for key,n in NOTAS.items():
  b=read(q/(key+'.json'))
  assert b['sha256']==sha(q/(key+'.png')) and b['artifact_sha256']==sha(a)
  views.append({**b,**copy(key+'.png'),'inspected':True,'observation':n})
 doc=dict(schema_version=1,stage='delivery',artifact=dict(path=str(a),sha256=sha(a)),target=dict(scene=data['scene'],collection=data['collection']),inspection=copy('inspection.json'),required_views=list(NOTAS),views=views,visual_assessment=dict(status='accepted',reviewer='Codex · revisión visual de la escena reabierta',reason='Ambos accesos son reconocibles, las esquinas cierran, la torre se lee desde las vías y la ornamentación deja libre el recorrido. La prueba en el motor se documenta por separado.'),open_defects=[])
 print('Imágenes empaquetadas',len(im[0]),'vistas',len(views))
 if art:save(p/'revision.json',doc)
 else:save(p/'estudio.json',doc)
if __name__=='__main__':publicar(*sys.argv[1:])
