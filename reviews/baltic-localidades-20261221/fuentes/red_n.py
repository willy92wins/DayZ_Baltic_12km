"""Control independiente de continuidad de la calle al límite del barrio, sin atravesar el solar reservado."""
from control_n import *
def alcanzar(graf,semilla,holgura=.16):
 vistos=set(semilla);red=sh.STRtree(graf);cola=list(semilla)
 while cola:
  h=cola.pop()
  for j in red.query(graf[h],predicate='dwithin',distance=holgura):
   if j not in vistos:cola.append(j);vistos.add(j)
 return vistos
def control(zona):
 r=T/zona;reg=read(r/'registro.json')if not zona.startswith('plan')else read(r/'obra.json')['nuevos'];urban=read(r/'urbanizacion.json');evidencia={}
 for k in BLOQUE:
  s=Solar(k)
  d=urban[k];reg0=[v for v in reg if v['k']==k and 'raiz'not in v]
  portales=[(x['id'],sh.LineString(b['p']))for x in reg0 for b in x.get('accesos',[])];futuro=encargo(k).guarda if k in SOL else sh.Polygon()
  fuera=[g for t,g in s.vias if t in ('caminos','pistas','principales','carreteras')or (k=='P01' and t=='playa')]
  calle=[sh.LineString(z['p'])for z in d['calles']]
  llegadas=[sh.LineString(z['p'])for z in d['pasos']]
  graf=fuera+calle+llegadas
  ini=[j for j,g in enumerate(fuera)if norm(sh.get_coordinates(g)-s.p).max()>213. or (k=='P01'and g.length>39.)]
  x=alcanzar(graf,ini,1.05);q=sh.union_all([graf[i] for i in x])
  perdidos=[j for j in range(len(fuera),len(graf))if j not in x]
  faltan=[h for h,a in portales if q.is_empty or a.distance(q)>.06]
  obst=[exterior(z)for z in reg0]+[futuro]+[g for tipo,g in s.fijos.values()if tipo in ('fijo','ferro','ribera','verde')]
  idx=[z['id']for z in reg0]+[0]*len(obst);red=sh.STRtree(obst)
  def choques(red,h,g):
   return [i for i in red.query(g.buffer(.61,quad_segs=12),predicate='intersects')if i>=len(obst)or idx[i]!=h]
  mal=[h for h,g in portales if choques(red,h,g)]
  if portales:
   h,g=portales[len(portales)//2];m=g.interpolate(.68,normalized=True)
   negativo=choques(sh.STRtree(obst+[m.buffer(.26)]),h,g)==[len(obst)]
  else:
   # Ninguna puerta nueva en las aldeas. Usar un eje real de la escena para comprobar el detector.
   g=(calle or fuera)[0];m=g.interpolate(.42,normalized=True)
   previo=choques(red,-1,g)
   negativo=set(choques(sh.STRtree(obst+[m.buffer(.26)]),-1,g))-set(previo)=={len(obst)}
  aislado=sh.LineString([s.p+[410,410],s.p+[411,411]])
  inalcanzable=len(graf)not in alcanzar(graf+[aislado],ini,1.05)
  cruce=[line.intersects(futuro)for line in calle]
  if k=='P01':assert len(ini)==1 and len(fuera)==1 and not calle
  print(k,'Exteriores',len(ini),'conexiones',len(graf),len(x),'islas',perdidos,'puertas',len(portales),'aisladas',faltan,'pasos',mal,'controles',negativo,inalcanzable,'solar',any(cruce),flush=True)
  evidencia[k]=dict(via='lancha'if k=='P01'else 'tierra',exteriores=len(ini),nuevos_ejes=len(calle),accesos_reserva=len(llegadas),portales=len(portales),sin_salida=faltan,aislados=perdidos,pasos_obstruidos=mal,control_negativo=bool(negativo and inalcanzable),cruce_solar=any(cruce))
 for q in evidencia.values():assert q['exteriores']and q['control_negativo']and not any(q[n]for n in ('sin_salida','aislados','pasos_obstruidos','cruce_solar'))
 save(r/'red-peatonal.json',dict(mundo=read(r/'wrp.json')['wrp']if not zona.startswith('plan')else WP,nucleos=evidencia,ancho_peatonal=1.22,tolerancia_cruces=1.05))
if __name__=='__main__':control(sys.argv[1])
