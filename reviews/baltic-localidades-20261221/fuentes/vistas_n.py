"""Plan de visita, solo en primera persona. Ajuste al hueco libre más próximo a la posición elegida."""
from control_n import *
FOTOS={
 'TO':[
 ('El dispensario desde la esquina de la plaza',(-64,47),(-41,64,2.4)),
 ('Entrando por la calle de Postas',(-111,103),(-119,142,3.4))],
 'MG':[
 ('Del apeadero a los comercios',(-28,17),(-53,42,3.6)),
 ('Patio de las cocheras y taberna',(29,-49),(-7,-59,3.2))],
 'LB':[
 ('El aserradero y la esquina del colmado',(77,40),(32,44,2.8)),
 ('Las huertas desde la curva de los manzanos',(-58,-19),(-34,-37,2.6))],
 'NA':[
 ('Plaza del comercio desde el oeste',(-69,12),(-32,25,3.5)),
 ('La calle de la aduana',(91,13),(46,17,3.2))],
 'IV':[('De la barrera a las casas altas',(-15,9),(-1,37,3.6))],
 'NJ':[('La vuelta a la tienda entre pinos',(4,-19),(44,-21,2.6))],
 'SI':[('Fachada futura del café y bajada desde el paseo',(40,5),(47,-23,2.7))],
 'SL':[
 ('La plaza y los baños del relevo',(54,-7),(84,2,2.9)),
 ('Casas de los aprendices y comercio',(-16,-51),(18,-57,3.6))],
 'GD':[
 ('El ensanche de la taberna y el almacén',(41,-11),(38,19,3.3)),
 ('Camino del lago bajo las casas de madera',(-93,19),(-52,31,2.6))],
 'SO':[
 ('Plaza de la baña entre los comercios',(-39,38),(0,56,3.8)),
 ('Las huertas junto al ramal',(3,-37),(-41,-32,2.4))],
 'PE':[
 ('El paseo que sube al invernadero',(31,0),(44,35,3.7)),
 ('Bloques de viviendas desde la calle de Jardineros',(-11,-36),(30,-24,4.2))],
 'KR':[('Las casas del dique y el futuro puesto de salvamento',(-62,20),(-48,51,3.3))],
 'SE':[('Casas de verano en el remanso',(8,23),(33,46,2.8))],
 'SH':[('Los talleres desde la plaza del varadero',(-37,-31),(-1,-41,3.5))],
 'KI':[('La entrada lateral desde los garajes',(5,-64),(24,-28,3.2))],
 'VS':[('El rincón de los semilleros',(-48,-24),(-29,4,2.7))],
 'NI':[('El apartadero del horno y el secadero',(42,2),(50,-27,2.6))],
 'VO':[('De la cooperativa a los puestos de mercado',(-76,14),(-36,22,3.4))],
 'BV':[('El paso de la tienda al embarcadero',(-52,-10),(-27,-22,2.4))],
 'VY':[('Las dachas en la curva de la ladera',(-14,50),(20,44,2.8))],
 'SV':[('El camino alto y las huertas del río',(-47,-56),(-18,-53,2.1))],
 'PL':[('Las cestas frente al colmado',(-24,-21),(-58,-5,2.6))],
 'SK':[('La madera y la calle corta',(-21,37),(-57,23,2.4))],
 'BA':[('Hacia el patio de maquinaria',(24,31),(61,28,2.8))],
 'KS':[('Mirador de las últimas casas',(-5,-33),(-41,-21,2.4))],
 'PU':[('Entre la biblioteca y el jardín del liceo',(-9,27),(-12,64,3.3))],
 'LY':[('Casas al pie de la orilla',(2,-21),(-5,0,1.9))],
 'ST':[('La entrada del bosque',(-16,-11),(-3,15,2.4))],
 'KP':[('El camino hacia la fortaleza',(-18,-16),(-7,4,2.5))],
 'NZ':[('La finca junto al arroyo',(-19,-18),(0,-18,2.1))],
 'MS':[('Las casas de la carretera',(12,12),(1,-7,2.3))],
 'LI':[('Patio de los resineros',(-4,-6),(-2,14,2.1))],
 'RD':[('El banco junto al camino',(11,13),(-10,6,2.1))],
 'SP':[('Los aparejos frente al lago',(-15,10),(-11,-10,1.85))],
 'GL':[('La reserva de heno de la granja',(-4,-17),(17,-5,2.3))],
 'YE':[('El pozo en la curva',(-4,7),(3,-12,1.9))],
 'ME':[('El banco del arroyo',(0,-19),(-4,3,2.1))],
 'LP':[('Las tres salidas del cruce',(-6,1),(17,6,2.1))],
 'LD':[('Huerta y toma de agua',(0,-7),(3,13,2.3))],
 'DU':[('Casas y redes del Ilmen',(-21,0),(7,6,2.1))],
 'P01':[('Desde la llegada en lancha',(12,20),(-7,-6,7.3))],
 'P02':[('Las ruinas bajas de la batería',(1,5),(-16,14,2.4))],
 'P03':[('La entrada de los transformadores',(-3,-8),(23,-11,3.8))],
 'P04':[('La garita desde el dique',(-13,10),(0,0,2.3))],
 'P07':[('Carrocerías del viejo depósito',(-11,-1),(-29,8,2.65))],
 'P08':[('El abrigo al final del ramal',(8,8),(-1,-6,1.9))],
 'P12':[('Los invernaderos escalonados',(13,-6),(28,11,1.95))],
 'P13':[('Las eras y el puesto de pesaje',(21,0),(-8,4,3.3)),('El desvío de la futura báscula',(44,-6),(9,-8,2.1))],
 'P14':[('De la lámpara a la tolva',(-12,-4),(2,25,4.4)),('Patio de las vagonetas',(0,11),(-22,21,2.9))],
 'P15':[('La cabaña de los guardas',(-8,-9),(6,11,2.2))],
 'P16':[('El paso bajo el secadero',(-9,-2),(8,-11,2.55))],
 'P18':[('El observatorio entre carrizos',(-9,-5),(0,2,2.3))],
 'P19':[('La torre desde la senda',(-7,15),(1,0,5.4))],
 'P20':[('La llegada al aserradero',(-17,3),(15,6,3.8)),('Del patio del Tigoda al almacén',(22,-19),(0,-5,2.8))],
 'P21':[('La venta desde el cruce',(19,14),(-8,2,3.2))],
 'P22':[('El secadero y la bajada al Peipus',(0,1),(-22,3,1.9))],
 'P23':[('El refugio desde la pasarela',(-13,3),(1,-1,1.92))],
 'P24':[('Tiendas en el claro',(-12,0),(6,-20,2.1))],
 'P25':[('El solar de colmenas y el cobertizo',(5,2),(-13,6,2.1))],
 'P26':[('El cobertizo de las barcas',(8,5),(-6,-1,2.45)),('Las tablas y la llegada al Ilmen',(85,1),(107,.2,.96))],
 'P27':[('La entrada de los talleres',(-3,-8),(20,2,2.95))]}
assert list(FOTOS)==BLOQUE
def posiciones(ciudad,datos):
 s=ciudad.s;v=[]
 fijos=[g for j,(t,g)in s.fijos.items()]
 altas=[casco(d)for d in datos if 'casco'in d]
 inmo=sh.STRtree(fijos+altas)
 alto=sh.STRtree([g for j,(t,g)in s.fijos.items()if ('house'in N[s.row(j)['model']]or 'bridge'in N[s.row(j)['model']])]+[casco(d)for d in datos if 'salidas'in d or d.get('clase_urbana')=='anexo'])
 t={d['id']:d for d in datos if 'antes'in d}
 for p,r,x in zip(s.xz,s.rad,s.verde):
  q=np.array(t[x['ids']]['raiz'][::2])if x['ids']in t else p
  if norm(q-s.p)<195:v.append([*q,max(r[0],r[1]*.83)])
 for d in datos:
  if d['uso']=='vegetación':
   r=tipo_veg(N.index(d['path']));v.append([*d['raiz'][::2],max(r[0],r[1]*.83)])
 return inmo,alto,np.asarray(v).reshape(-1,3)
def elegir(c,z,toma,num):
 nombre,feet,target=toma;origen=c.o+feet;meta=c.o+target[:2];at=[meta[0],float(elev(meta))+target[2],meta[1]]
 ti,ok,veg=z
 j=np.arange(910);a=2.39996323*j
 ps=origen+.318*np.sqrt(j[:,None])*np.stack([np.cos(a),np.sin(a)],axis=1)
 piy=sh.points(ps)
 ids=ti.nearest(piy);m=sh.distance(ti.geometries[ids],piy)
 corte=veg[norm(veg[:,:2]-origen)<32.]
 if not len(corte):corte=np.array([[*origen+100.,.1]])
 w=(norm(ps[:,None,:]-corte[None,:,:2])-corte[None,:,2]).min(1)
 g=elev(ps);dt=np.ptp(elev(ps[:,None,:]+np.array([[.66,0],[-.66,0],[0,.66],[0,-.66]])),axis=1)
 mov=norm(ps-origen)
 mask=(w>1.17)&(m>1.45)&(g>1.4)&(dt<.139)&(calidad(ps)==0)
 if not mask.any():raise RuntimeError(('sin posición',c.k,num,m.max(),w.max(),dt.min()))
 ps,m,w,g,dt,mov=[t[mask]for t in (ps,m,w,g,dt,mov)]
 coste=mov+.19*dt-.09*np.minimum(m,3.8)-.09*np.minimum(w,4.)
 # Penalizar un objeto opaco cerca del jugador en el centro y en las dos diagonales.
 iz=un(meta-origen)@giro(90.)
 risk=np.zeros(len(ps))
 lateral=0
 for side in (-.34,0.,.34):
  dx=un(meta-ps+side*norm(ps-meta)[:,None]*iz)
  rayos=ps[:,None,:]+dx[:,None,:]*np.arange(1.,13.,1.)[None,:,None]
  test=sh.points(rayos)
  ed=sh.distance(ok.geometries[ok.nearest(test.ravel()).reshape(test.shape)],test)if len(ok)else np.full(test.shape,50.)
  arb=np.vstack([(norm(uv[None,:,:]-corte[:,None,:2])-corte[:,None,2]*.74).min(0) for uv in rayos])
  pen=np.maximum(0,(np.minimum(ed,arb)<.18)*(12-np.arange(1.,13.)))
  risk+=pen.max(1)*(.44 if side else 1.33)
 i=np.argmin(coste+risk)
 pp=ps[i];pos=[pp[0],g[i],pp[1]];vid='V%02d'%num
 print(vid,c.k,np.round(pp-c.o,1),round(m[i],1),round(w[i],1),round(risk[i],2))
 return [vid,NOMBRES[c.k]+' · '+nombre,pos,at],dict(id=vid,ref=c.r.ref if c.r else (EQUIPOS[c.k][0][0]if c.k in EQUIPOS else c.k),sector=K.get(c.k,c.k),ground=g[i],support=0.,geo=m[i],vegetacion=w[i],clear=min(m[i],w[i]),desnivel=dt[i],distancia=norm(pp-meta),k=c.k,nombre=nombre,riesgo=risk[i])
def orillas(datos,inicio):
 from ribera_n import aguas,orilla
 c=Ciudad('SV');s=c.s;reg=[d for d in datos if d['k']=='SV']
 _,_,veg=posiciones(c,reg)
 solidos=sh.STRtree([g for j,(t,g)in s.fijos.items()if t!='ribera']+[casco(v)for v in reg if 'casco'in v])
 for j,(nombre,p,meta)in enumerate([('Orédezh desde el camino alto',[7935.17,6824.36],[7952,6811]),
   ('Vuelta del río desde la otra margen',[7973.72,6815.45],[7954,6815]),
   ('El paso de grava bajo la huerta',[7849.98,6720.82],[7852,6706]),
   ('El estrecho junto al vivero',[7919.76,6704.95],[7893,6716]),
   ('La curva del bosque desde la orilla sur',[8007.01,6776.31],[8009,6792])]):
  pt=np.array(p);meta=np.array(meta);vid='V%02d'%(inicio+j)
  m,g,w=orilla(pt[None],aguas()[1],relieve())
  v,gr,agua=orilla(meta[None],aguas()[1],relieve())
  nivel=float(m[0]);y=float(agua[0])
  paso=float(np.ptp(elev(pt+np.array([[.66,0],[-.66,0],[0,.66],[0,-.66]]))))
  dist=norm(pt-meta)
  fijas=solidos.geometries[solidos.nearest(sh.Point(pt))].distance(sh.Point(pt))
  margen=float((norm(veg[:,:2]-pt)-veg[:,2]).min())
  assert fijas>3 and margen>2.8 and max(float(g[0]),float(w[0]))<nivel-.2 and calidad(pt)==0 and paso<.235
  assert y>max(float(v[0]),float(gr[0]))and abs(y-3.975)<.0001
  t=np.linspace(.035,.98,45);ray=pt*(1-t[:,None])+t[:,None]*meta
  hh,gh,wh=orilla(ray,aguas()[1],relieve())
  assert np.max(np.maximum(hh,gh)-((nivel+1.55)*(1-t)+(y+.05)*t))<.001
  hueco=float((norm(ray[:,None,:]-veg[None,:,:2])-veg[None,:,2]*.83).min())
  assert hueco>.75
  a=[vid,NOMBRES['SV']+' · '+nombre,[p[0],nivel,p[1]],[int(meta[0]),y+.05,int(meta[1])]]
  b=dict(id=vid,ref='SV',sector=K['SV'],ground=nivel,support=0.,geo=fijas,vegetacion=margen,clear=min(fijas,margen),
   desnivel=paso,distancia=dist,k='SV',nombre=nombre,riesgo=0,margen_visual=hueco)
  print(vid,'SV',p,'altura',nivel,'vista',hueco)
  yield a,b
def preparar(nativo):
 root=T/nativo;es=nativo.startswith('plan')
 if es:
  x=read(root/'obra.json');datos=x['nuevos']+x['cambios']
 else:
  datos=read(root/'registro.json')+read(root/'ajustes.json')
  assert sha(root/'final'/WRP)==read(root/'wrp.json')['wrp']==read(root/'accesos.json')['mundo']
 esc=x if es else read(root/'seleccion.json');utilizar(zona_alturas(esc))
 todas=[];aux=[]
 pendientes=[]
 for k in BLOQUE:
  c=Ciudad(k);z=posiciones(c,[d for d in datos if d['k']==k])
  for toma in FOTOS[k]:
   try:f,a=elegir(c,z,toma,len(todas)+len(pendientes)+1);todas.append(f);aux.append(a)
   except RuntimeError as err:pendientes.append(str(err))
 assert not pendientes,pendientes
 if esc['nodos']:
  for f,a in orillas(datos,len(todas)+1):todas.append(f);aux.append(a)
  assert len(todas)==78
 if not es:save(root/'camaras.json',dict(mundo=read(root/'wrp.json')['wrp'],fuente=sha(F/'vistas_n.py'),filas=todas,datos=aux))
 else:print('riesgos',[(v['id'],v['k'],round(v['riesgo'],2))for v in aux if v['riesgo']>3.1],flush=True)
if __name__=='__main__':preparar(sys.argv[1])
