from conservarRS import *
def pruebaV():
 g=read(D/'V/orillasV.json')
 assert g['contacto_identico'] and g['piezas_de_cruce']==121 and g['min_asfalto_vertices_m']>1.0
 q=read(D/'V/Baltic-Riberas51.json')
 assert len(q['modelos_leidos'])==229 and q['mundo']==g['mundo']and q['prefinal']==g['anterior']
 assert q['malla_sin_regenerar'] and q['padre']==read(O/'Baltic-Vruda.json')['mapa']
 assert q['transiciones_V']==g and q['archivos']==read(pub/'V/Baltic-Riberas51.json')['archivos']
 ed=pub/'V/Riberas51-V.zip'
 h=read(D/'V/Riberas51-V.json')
 assert h==read(ed.with_suffix('.json'))and h['mapa']==q['mapa'] and h['sha256']==sha(ed)
 assert len(h['modelos'])==767
 copy(ed,R/'edicion'/ed.name)
 copy(ed.with_suffix('.json'),R/'edicion'/ed.with_suffix('.json').name)
 for f in ('vFicha.py','vMatas.py','vSuelo.py','vCompara.py','paqueteV.py','edicionV.py','visitaV.py','camarasV.json','conservarV.py'):
  guardar(f)
 for p in (D/'V/plantas').glob('*.npy'):guardar(p.relative_to(D))
 for p in (D/'V').glob('*.json'):
  if p.name not in ('notas.json','texto.json','Riberas51-V.json'):
   copy(p,R/'evidencia/V'/p.name)
 for n in ('native.log',):copy(D/'V'/n,R/'evidencia/V'/n)
 copy(D/'U/notas.json',R/'evidencia/U/notas.json')
 print('Edición respaldada',q['mapa'][:12],h['sha256'][:12])
if __name__=='__main__':pruebaV()
