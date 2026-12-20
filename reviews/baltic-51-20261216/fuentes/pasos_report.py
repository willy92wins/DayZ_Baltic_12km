from conservar51 import *
import itertools
def inspection():
 root=D/'M'
 info=read(root/'Baltic-Riberas51.json')
 manual=read(O/'Baltic-Carreteras.json')['viales']['pasos_a_nivel']
 pairs=sorted((math.dist(x['x'],y['x']),x['k'],y['k'])for x,y in itertools.combinations(manual,2))
 a=read(D/'colision-J.json');k=read(D/'colision-K.json')
 b=read(root/'colision-L.json')
 assert (a['wrp']==read(O/'Baltic-Vruda.json')['mundo'] and a['samples']==b['samples'])
 assert b['wrp']==info['mundo'] and sha(root/'colision-L.json')==info['control_colision']
 assert len(manual)==len(b['rows'])==len(a['rows'])==17
 assert pairs[0][1:]==('O-H','O-H') and pairs[1][0]>220
 assert 42.<pairs[0][0]<42.05
 geo=[]
 for row,start,was,end in zip(manual,a['rows'],k['rows'],b['rows'],strict=True):
  for set0 in (start,was,end):
   assert row['k']==set0['key'] and row['train']==set0['rail'] and abs(row['s']-set0['s'])<1e-5
   assert set0['samples']==17289 and set0['dx']==.025 and len(set0['width_samples'])==9
   assert set0['colision'] and min(set0['rail_rd'],set0['rail_g'],set0['terrain'])>set0['road_g']
  if row['k']!='O-H':assert was==end
  def values(name):return [x['drive'][name][0]for x in (start,end)]
  overall=values('curvature_km');central=values('zone_km')
  assert overall[0]>overall[1]
  assert set(end['models'])&set(int(i)for i in info['modelos_leidos'])
  geo.append(dict(via=row['k'],linea=row['train'],xz=[round(q,2)for q in row['x']],recorrido_m=round(row['s'],4),curvatura=overall,centro=central,angulo_grados=round(row['angle'],2),muestras=end['samples'],geometria_firme=end['colision'],rodaje=row['k']=='O-H'))
 geo.sort(key=lambda t:(not t['rodaje'],t['via'],t['recorrido_m']))
 q=dict(mapa=info['mapa'],base=info['padre'],muestras=b['samples'],procedencia=info['control_colision'],medida='Máximo de curvatura vertical del perfil de contacto del firme, en 1/km. Se suaviza con una gaussiana de sigma 0,38 m. Cada par da antes y después en los mismos puntos. El entorno incluye 23 m a cada lado. El centro abarca 4 m a cada lado. El muestreo se extiende hasta 24 m para dejar margen al filtro.',pasos=geo,separacion_doble_m=round(pairs[0][0],3),siguiente_pareja_m=round(pairs[1][0],3),afectados=len(set(k['key']for k in a['rows'])),centro_aumenta=sum(int(v['centro'][1]>v['centro'][0])for v in geo))
 assert q['afectados']==16 and q['muestras']==293913 and q['centro_aumenta']==7
 put(root/'pasos51.json',enc(q))
 for n in ('conduccion-M.json','rodaje-plano-K.json','rodaje-plano-M.json','aceleraciones.json','contraste.json','pasos51.json'):copy(root/n,R/'evidencia/M'/n)
 for n in ('comparacion_real.py','comparar51.py','apoyo_real.py','pasos_report.py'):copy(D/n,R/'fuentes'/n)
 print('Perfil de contacto',len(geo),q['muestras'],q['centro_aumenta'],'origen',q['procedencia'][:8])
if __name__=='__main__':inspection()
