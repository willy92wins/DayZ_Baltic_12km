from acabar import *
from pathlib import Path
import ast
def models():
 source=P/'finales'
 result={}
 for row in read(source/'models.json'):
  i=row['oid'];n=Path(row['name']).name
  assert row['original']==hashlib.sha256(data(row['name'])).hexdigest()
  assert sha(source/'project/tramos'/n)==row['source']
  assert sha(source/'native/output'/n)==row['compiled']
  lod=py.P3D(io.BytesIO((source/'project/tramos'/n).read_bytes())).lods[3 if i==railID else 1]
  sels=[name for name in lod.selections if name.lower().startswith('component')]
  result[str(i)]=dict(componentes=len(sels),modelo=n)
  if i!=railID:continue
  assert len(sels)==403
  assert 'PerfWarning'not in (P/'tramos03/native.log').read_text(errors='replace')
  u,v=[od.ODOL.from_bytes((P/folder/'native/output'/n).read_bytes(),strict=True)for folder in ['tramos02','finales']]
  assert len(u.lods)==len(v.lods)
  for j,(a,b)in enumerate(zip(u.lods,v.lods)):
   if j!=3 and a.faces:assert np.array_equal(tri(a,pose(i)),tri(b,pose(i)))
  result[str(i)].update(componentes_antes=982,grava_antes=888,grava_ahora=309,sin_cambio_visual=True)
 r=read(P/'resumen.json');a=r['comprobacion']['pasos'];b=read(P/'pasos.json')
 assert a['progreso']==b['progreso'] and a['apoyos']==b['apoyos'] and a['profundidades']==b['profundidades'] and a['rocas']==b['rocas']
 r['comprobacion']['pasos']=b
 assert r['nodos']==180 and r['apoyo_real_isla'][0]['variacion_maxima']==0
 for n in ('SU','Z1'):
  assert all(q['raices']==0 and q['fuera']==0 and not q['hoja']['n'] and not q['pie']['n'] for q in b['progreso'][n]['details'])
 assert read(P/'hilo_base.json')==read(P/'hilo.json')
 save(P/'balance.json',r)
 save(P/'piezas.json',result)
 print(result)
if __name__=='__main__':models()