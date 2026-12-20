from respaldo_x import *
def preparar():
 p=D/'muestras'
 log=D/'visitaF/recibos/3add83b5d839.json'
 f=read(log)
 assert f['verdict']=='INCONCLUSIVE' and not f['clean']
 mapa=read(O/'Baltic-Recorrido.json')['mapa']
 assert mapa==read(D/'visitaF/geo-views.json')['package']
 r=p/'Baltic-Recorrido-Visitas.json'
 j=read(r)
 assert j['mapa']==mapa and not j['fotos_del_zip'] and sum(len(s['sitios'])for s in j['sesiones'])==16
 j['visita_sin_fotos']=dict(mapa=mapa,estado=f['verdict'],recibo=sha(log),intento='3add83b5d839',detalle='El cliente no respondió al puente. Se conserva el recibo del intento en el apartado técnico.')
 save(r,j)
 indices=read(p/'Baltic-Recorrido-Fotos/indice.json')['items']
 assert len(indices)==61
 fps=[f for a in indices for f in a['frames']]
 assert len(fps)==len(set(f['sha'] for f in fps))==255
 assert {f['file']for f in fps}=={n for doc in read(D/'Recorrido-laminas.json')for n in doc['files']}
 for f in fps:assert sha(p/'Baltic-Recorrido-Fotos'/f['file'])==f['sha']
 for src in p.rglob('*'):
  if src.is_file():put(src,O/src.relative_to(p))
 put(D/'3d-0foto.png',O/'Baltic-Recorrido-Esquema.png')
 print(len(fps),len(indices),j['visita_sin_fotos']['estado'])
if __name__=='__main__':preparar()
