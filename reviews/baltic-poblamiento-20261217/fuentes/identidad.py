from lotes import *
# Los cuatro modelos son encargos posteriores. Ninguno se serializa como objeto en la escena.
propuestas={
'M01':dict(localidad='Moskovski',nombre='Terminal y reloj',rotulo='МОСКОВСКИЙ ВОКЗАЛ',
  programa='Vestíbulo de ladrillo revocado, zócalo de piedra y cubierta de chapa. Un cuerpo más alto en el eje del reloj, alas bajas y marquesina hacia los topes. Que se pueda cruzar del andén a la plaza.',
  cuerpo=[0,0,37,13],accesorio=[0,-7.45,17,1.9],detalle='Marquesina sobre el acceso ferroviario',altura='Cornisa de 9 a 11 m y reloj de unos 18 m sobre el suelo.',
  proteger='Frente sur hacia el ferrocarril y puerta lateral oeste hacia el quiosco. Conservar el acceso por la plaza y dejar el tope real y el poste de vía fuera de la obra.',
  entradas=[('Andén',0,-6.5,0,-9),('Plaza oeste',-18.5,4.8,-21,4.8)],fotos=['V60','V45','V44']),
'B01':dict(localidad='Begunitsy',nombre='Casa de cultura',rotulo='ДОМ КУЛЬТУРЫ',
  programa='Salón de una planta y altillo de madera, faldones sencillos y pórtico bajo. Letrero de letras sueltas, puerta doble hacia el centro y salida trasera al huerto.',
  cuerpo=[0,.55,18,10],accesorio=[0,-5.45,6.4,2],detalle='Pórtico de madera',altura='Alero de unos 4,5 m y cumbrera de 7 a 8 m.',
  proteger='La entrada da a la bomba y los bancos junto a la curva. No cerrar el claro entre el comercio y la parada ni empujar la trasera sobre la linde.',
  entradas=[('Pórtico',0,-4.45,0,-7),('Patio',-5,5.55,-5,7)],fotos=['V58','V48','V49']),
'U01':dict(localidad='Ust-Luga · orilla',nombre='Capitanía y señal',rotulo='УСТЬ-ЛУГА',
  programa='Oficina baja con porche, caseta acristalada hacia el agua y una señal de enfilación de listones rojiblancos sobre bastidor. Mantener el acceso a pie por tierra. La señal se plantea como referencia visual.',
  cuerpo=[1.6,.15,13,8.5],accesorio=[-7.9,-2.8,2.4,2.4],detalle='Bastidor de la señal en el mismo solar',altura='Cabina de 6 a 7 m y señal de unos 11 m.',
  proteger='La fachada de observación mira al NNO. Dejar libre la senda al golfo, la playa de varada y el borde de la zona húmeda. Sin rellenos sobre el agua.',
  entradas=[('Mirador',3.9,-4.1,3.9,-6.5),('Redes',1.6,4.4,1.6,6.5)],fotos=['V53','V54']),
'U02':dict(localidad='Ust-Luga · cota alta',nombre='Pórtico maderero',rotulo='ЛЕСНОЙ ТЕРМИНАЛ',
  programa='Celosía de acero gastado y travesaño ocre, con pasarela alta y pequeña cabina lateral. El vano permite ver la madera a través de la estructura. Hito estático, sin maquinaria móvil.',
  cuerpo=[0,0,29,12],accesorio=[11.6,-6.8,4,1.6],detalle='Cabina elevada en el extremo norte',altura='Travesaño a unos 11 m y gálibo de diseño de 6 m bajo el vano.',
  proteger='Mantener el eje norte-sur libre bajo el pórtico. La carga entra por la esquina sureste entre el contenedor y las trozas. El primer par de pilares se retrasa hasta Z 8797,2 o más al norte. Conservar la senda al golfo y el paso peatonal por el extremo norte.',
  entradas=[('Pasarela este',13.5,-6,13.5,-9),('Entrada sureste',-14.5,-3.44801,-17,-6.44680)],fotos=['V59','V56','V55'])}
def reparto(root):
 entrada=read(root/'Baltic-Poblacion.json')
 h,g=firme();a=traer()
 assert code(h.tobytes())==entrada['terreno']['alturas']
 suelos=viales(root)
 vias=read(D0/'transito.json')['exteriores']
 lotes=[]
 for q in a:
  if not q.futuro:continue
  t=ref_publica(q)
  d=propuestas[t].copy()
  r=q.huella
  def puntos(p):return np.round(np.asarray(p),5).tolist()
  def sublote(k):
   x,z,w,l=d.pop(k)
   b=rect(q.rel(x,z),q.a,w,l)
   assert r.contains(b),(q.ref,k)
   return dict(centro=puntos(q.rel(x,z)),ancho=w,fondo=l,esquinas=puntos(sh.get_coordinates(b)[:-1]))
  encargo={k:sublote(k) for k in ('cuerpo','accesorio')}
  accesos=[]
  for nom,x,z,x1,z1 in d.pop('entradas'):
   vec=q.rel(x1,z1)
   assert r.boundary.distance(sh.Point(vec))<.001
   accesos.append(dict(nombre=nom,umbral=puntos(q.rel(x,z)),borde=puntos(vec),cota=float(coords(h,vec))))
  route,=[d for d in vias if d['id']==q.ref]
  y=coords(h,muestreo(r))
  verts,co,ix,es,sc,rad=finales(q.zona)
  dd=sh.distance(sh.points(xz(co)),r)
  radio=float(np.min(dd-rad[:,2]));ramas=float(np.min(dd-rad[:,0]))
  piezas=[p for p in a if p.loc==q.loc and not p.futuro]
  cerca=min(piezas,key=lambda p:p.solido.distance(r))
  libre=float(cerca.solido.distance(r))
  assert r.disjoint(suelos)and radio>0 and ramas>0 and libre>0
  linderos={k:min(r.distance(ll) for j,ll in vv)for k,vv in pasos(q.loc).items()if vv}
  linderos={k:v for k,v in linderos.items()if v<200.}
  assert float(np.ptp(y))<.03
  lotes.append(dict(id=t,sector=q.loc,**d,centro=puntos(q.p),y=round(g[clave(q)],5),ancho=q.w,fondo=q.l,
   giro_x_hacia_z=q.a,frente_desde_norte=round((180.-q.a)%360.,3),frente_vector=puntos(-q.es[1]),
   esquinas=puntos(sh.get_coordinates(r)[:-1]),accesos=accesos,propuesta=encargo,
   salida_pie=puntos(route['p']),suelo=[float(y.min()),float(y.max())],distancias=dict(inventario_mas_cercano=cerca.ref,separacion=round(libre,3),arbol_tronco=round(radio,3),arbol_copa=round(ramas,3),rodadura_visual=round(suelos.distance(r),3),ejes={k:round(x,3)for k,x in linderos.items()})))
 man=read(D0/'maniobra.json')
 for lot in lotes:
  sal=man['salidas'][lot['id']]
  for camino in sal:
   v=next(x for x in lot['accesos'] if x['nombre']==camino['nombre'])
   assert norm(matriz(camino['desde_borde'][0])-v['borde'])<.002
   v['itinerario_pie']=camino
  if lot['id']=='U02':
   m=man['carga']
   acc=lot['accesos'][-1]
   assert norm(matriz(acc['borde'])-m['entrada'][0])<.001 and norm(matriz(acc['umbral'])-m['entrada'][1])<.001
   lot['giro_camion']=m
  assert len(sal)+int(lot['id']=='U02')==len(lot['accesos'])
 return dict(mapa=entrada['mapa'],mundo=entrada['mundo'],estado='Reserva vacía. Propuesta de diseño para modelar aparte.',unidades='Metros locales. Pares X este y Z norte. Y altura absoluta. Azimut del frente en sentido horario desde el norte. Giro local respecto al eje X positivo hacia Z positivo.',lotes=lotes)
if __name__=='__main__':
 root=TALLER/sys.argv[1]
 obj=reparto(root);save(root/'hitos.json',obj)
 print([(v['id'],v['frente_desde_norte'],v['distancias']['rodadura_visual'])for v in obj['lotes']])
