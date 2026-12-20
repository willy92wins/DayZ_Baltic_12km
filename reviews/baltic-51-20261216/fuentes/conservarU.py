from conservarRS import *
def pruebaU():
 g=read(D/'U/orillasU.json')
 assert g['contacto_identico'] and g['piezas_de_cruce']==121 and g['min_asfalto_vertices_m']>1.0
 q=read(D/'U/Baltic-Riberas51.json')
 assert len(q['modelos_leidos'])==229 and q['mundo']==g['mundo']and q['prefinal']==g['anterior']
 assert q['malla_sin_regenerar'] and q['padre']==read(O/'Baltic-Vruda.json')['mapa']
 assert q['transiciones_U']==g and q['archivos']==read(pub/'U/Baltic-Riberas51.json')['archivos']
 ed=pub/'U/Riberas51-U.zip'
 h=read(D/'U/Riberas51-U.json')
 assert h==read(ed.with_suffix('.json'))and h['mapa']==q['mapa'] and h['sha256']==sha(ed)
 assert len(h['modelos'])==767
 copy(ed,R/'edicion'/ed.name)
 copy(ed.with_suffix('.json'),R/'edicion'/ed.with_suffix('.json').name)
 for f in ('uLuz.py','uBank.py','uCompara.py','paqueteU.py','edicionU.py','visitaU.py','camarasU.json','conservarU.py'):
  guardar(f)
 for p in (D/'U/plantas').glob('*.npy'):guardar(p.relative_to(D))
 for p in (D/'U').glob('*.json'):
  if p.name not in ('notas.json','texto.json','Riberas51-U.json'):
   copy(p,R/'evidencia/U'/p.name)
 for n in ('native.log',):copy(D/'U'/n,R/'evidencia/U'/n)
 for n in ('brotes.json','caucesT.json','notas.json'):
  copy(D/'T'/n,R/'evidencia/T'/n)
 print('Edición respaldada',q['mapa'][:12],h['sha256'][:12])
if __name__=='__main__':pruebaU()
