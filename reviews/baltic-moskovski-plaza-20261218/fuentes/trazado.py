"""Replanteo en la base ortonormal de la estación. Todo en metros."""
from lectura_barrio import *
import shapely.affinity as af
from math import cos,sin,pi,hypot
A=np.asarray
def eje(pts):return sh.LineString(pts)
def spline(*pts,n=20):
 # Cúbicas de Bézier concatenadas, con extremos compartidos.
 assert (len(pts)-1)%3==0
 q=np.asarray(pts,float)
 t=np.linspace(0,1,n+1)
 b=np.array([(1-t)**3,3*t*(1-t)**2,3*t**2*(1-t),t**3]).T
 return np.vstack([(b@q[i:i+4])[:-1]for i in range(0,len(q)-1,3)]+[q[-1:]])
def mancha(*partes):
 q=np.vstack(partes)
 return sh.Polygon(q).simplify(.004)
def vuelta(geom,r=.33):
 return geom.buffer(r,quad_segs=12).buffer(-r,quad_segs=12).simplify(.007)
def oval(x,y,a,b,g=0,n=20):return af.rotate(af.scale(sh.Point(x,y).buffer(1,quad_segs=n),a,b),g,origin=(x,y))
def linea(g,p):
 pts=sh.get_coordinates(g);p0=A(p)
 return pts[np.argmin(np.sum((pts-p0)**2,axis=1))]
def borde(pts,d):
 ab=A(pts)
 v=np.gradient(ab,axis=0)
 uv=v[:,[1,0]]*[-1.,1.]/np.linalg.norm(v,axis=1)[:,None]
 return ab+uv*np.broadcast_to(d,(len(ab),))[:,None]
def banda(p,d):return mancha(borde(p,d),borde(p,-A(d))[::-1])
def distancia(pts):return np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
@lru_cache(1)
def medidas():
 d=inventario()
 andenes=d[19400036]
 edificio=d[19402512]
 acera=d[19401591]
 def real(q):
  modelo0,h=modelo(q['path'])
  assert h==q['sha']
  l=nearlod(modelo0,3e15)
  return vs(l,q['m'])
 z=real(acera)
 assert np.ptp(z[:,2])<1.e-4
 q=real(andenes);ap=np.unique(q[(q[:,1]>-24.8)&(q[:,0]<-3.)].round(5),axis=0)
 assert len(ap)==3
 ap=ap[np.argsort(ap[:,0])]
 r=real(edificio)
 assert abs(r[:,0].min()+20.76)<.002 and abs(r[:,1].min()+8.948)<.002
 i=real(acera);i=i[np.argsort(i[:,0])[-2:]]
 assert i[0,1]<i[1,1]
 qs={}
 for j in (19402476,19402484):
  k=d[j];p=np.array(k['vis'].convex_hull.exterior.coords)
  qs[j]=k['vis']
 return dict(inicio=ap,acera=i,norte=qs[19402484],sur=qs[19402476])
# Recorrido deseado del pequeño transporte. La calle tiene paso estrecho junto al portal.
VIA=spline((-28.54,11.86),(-24.4,9.91),(-21.70,8.25),(-21.70,3.90),
 (-21.70,1.3),(-21.72,-1.85),(-21.70,-4.05),
 (-21.65,-9.6),(-17.54,-9.88),(-15.27,-12.68),
 (-12.94,-15.55),(-12.72,-18.48),(-14.94,-22.74),n=44)
GIRO=spline((-27.42,-27.58),(-23.56,-24.76),(-18.24,-24.16),(-18.52,-19.02),
 (-18.77,-14.5),(-21.65,-10.65),(-21.70,-4.05),n=48)
# Bancos enfrentados al tránsito peatonal y no en el camino de salida.
ABEDUL=(-10.95,-11.16,1.57,1.57,0.)
JARDIN=(11.27,-12.97,3.56,1.82,-7.0)
ESPERA=[(-8.60,-11.37,80,0),(6.67,-12.33,-76,1),(11.81,-10.21, 174,2)]
LUZ=[(-6.78,-13.83,6,0),(5.16,-14.13,-9,1),(-19.34,-4.84,89,2)]
# Unidad de estación, pequeño punto de correo al que se llega desde la acera.
BUZON=(-19.09,1.59,-90)
# Al norte se recupera la acera entre el callejón y el arbolado.
def urbanizar(ref):
 i=ref['acera']
 portal=[[-18.45,3.20],[-19.42,3.20],[-19.42,6.38],[-18.45,6.38]]
 frente=mancha([[-18.47,-5.84],[-8.99,-5.84],[-8.99,-7.70],[8.99,-7.70],[8.99,-5.84],[18.49,-5.84],[18.49,-5.7],[20.06,-5.7]],
  spline((20.06,-7.88),(20.06,-9.42),(19.55,-10.21),(18.18,-10.56),
         (16.15,-11.09),(16.56,-13.52),(14.96,-14.81),
         (12.27,-16.96),(8.62,-15.75),(5.94,-15.77),
         (2.18,-15.78),(-.91,-15.11),(-2.41,-18.04),
         (-3.38,-19.94),(-3.14,-22.60),(-3.15,-24.39)),
  [[-3.18,-24.82],[-5.48,-24.86]],
  spline((-5.49,-24.46),(-5.52,-23.01),(-5.86,-20.47),(-6.0,-18.23),
         (-6.14,-15.96),(-6.75,-15.14),(-8.66,-14.71),
         (-11.55,-14.07),(-13.44,-14.46),(-15.17,-14.04),
         (-17.95,-13.38),(-19.41,-11.94),(-20.37,-10.96)),
  [[-20.40,-7.33],[-18.47,-7.33]])
 # El paso sobre la calle mantiene la rasante del eje y deja el triángulo de la manzana.
 vi=VIA[13:-21]
 xs=distancia(vi)
 via=banda(vi,np.interp(xs,[0,3.4,6.8,13.4,16.,20.,xs[-1]],[3.00,2.38,1.87,1.87,2.1,2.7,3.1]))
 sur=ref['sur'];norte=ref['norte']
 f1=linea(sur,[-15.426,-15.618]);f2=linea(sur,[-8.95,-18.86])
 n1=linea(norte,[-23.136,5.8]);n2=linea(norte,[-20.583,11.712])
 d=A([-.447,-.894])
 curva=mancha(spline(f1+d*.74,(-16.15,-15.24),(-17.16,-14.68),(-18.33,-13.6)),
  [[-17.8,-11.28],[-15.38,-10.94]],
  spline((-15.38,-10.94),(-13.11,-12.69),(-12.18,-13.44),(-10.52,-14.88),
          (-8.97,-16.22),(-8.88,-18.64),f2+d*.74))
 lado=mancha([[-18.42,-9.74],[-18.42,3.20]],portal[1:3],[[-18.42,6.38],[-18.42,7.92]],
  spline((-18.78,7.92),(-20.36,7.92),(-20.24,10.65),n2+[-.72,.31]),
  [n1+[-.76,.33],[-24.62,5.11],[-24.64,4.35]],
  spline((-24.64,4.35),(-24.72,3.16),(-25.10,2.01),(-25.37,1.82)),
  [i[1,:2]-.035*A([.878,-.48]),i[0,:2]-.035*A([.878,-.48]),[-24.14,-2.36]],
  spline((-24.14,-2.36),(-24.26,-3.82),(-25.86,-6.04),(-26.69,-7.68),
         (-27.74,-9.40),(-28.26,-11.08),(-30.45,-12.57),
         (-31.95,-12.91),(-32.68,-13.58),(-33.34,-15.48)),
  [[-31.71,-16.13]],
  spline((-31.71,-16.13),(-31.23,-15.02),(-31.08,-14.65),(-30.06,-13.86),
         (-28.9,-12.96),(-27.49,-10.27),(-25.89,-9.77),
         (-24.35,-9.27),(-24.5,-11.44),(-22.7,-12.74),
         (-21.01,-13.97),(-20.1,-16.27),(-19.89,-17.83)),
  [[-20.97,-22.94],[-17.74,-24.86],[-13.3,-21.38],[-10.75,-19.05],[-12.02,-15.08],[-16.1,-13.02]])
 # Linde del quiosco. Entra por el lado del tablón y bordea la pareja de abedules.
 ronda=spline((-19.76,-15.74),(-21.42,-18.54),(-24.35,-19.55),(-26.52,-20.14),
  (-28.70,-21.03),(-30.62,-20.37),(-31.37,-20.02))
 quiosco=banda(ronda,np.linspace(1.02,.76,len(ronda)))
 noroeste=sh.Polygon([[-26.42,7.54],[-23.45,5.65],[-23.10,3.14],[-20.,3.72],[-19.47,7.07],n2+[-.10,-.31],[-23.73,12.86]])
 final=sh.Polygon([[-21.45,-23.37],[-18.43,-25.94],[-13.5,-22.63],[-9.65,-19.47],[-11.47,-15.21],[-17.93,-13.06],[-19.91,-16.43]])
 este=sh.box(18.47,-7.27,20.06,7.92)
 atras=sh.box(-19.50,6.47,19.,7.92)
 caja=sh.box(-18.48,-5.84,18.48,6.46)
 rampa=sh.box(-8.99,-7.70,8.99,-5.14)
 lateral=sh.box(-19.42,3.20,-18.38,6.38)
 piezas=dict(sur=frente,rodada=via,curva=curva,lado=lado,ronda=quiosco,norte=noroeste,cola=final,oriente=este,servicio=atras)
 for k,g in piezas.items():assert g.is_valid,(k,sh.is_valid_reason(g))
 bruto=vuelta(sh.union_all(list(piezas.values())),.69)
 # Dejar resguardos para las raíces y limpiar la junta de las dos aceras.
 d=inventario()
 recorte=sh.union_all([d[19402458]['geo'].buffer(1.03),d[19402459]['geo'].buffer(.28),
               d[19401603]['geo'].buffer(.41),d[19401604]['geo'].buffer(.4)])
 bruto=bruto.difference(recorte).buffer(-.27).buffer(.27).simplify(.015)
 bruto=bruto.difference(d[19401591]['piso'].buffer(-.025))
 # Ajustar los remates a los paños de asfalto que ya vienen en el paquete.
 norte_corte=sh.Polygon([n1+[-1.42,.605],n2+[-1.42,.605],[-30.,20.],[-37.,5.],[-30.,3.]])
 bruto=bruto.difference(norte_corte)
 fondos=sh.Polygon([[-27.,-23.9],[-20.72,-22.89],[-17.42,-24.01],[-9.43,-19.86],[-6.,-18.01],[-6.,-28.],[-27.,-28.]])
 bruto=bruto.difference(fondos).difference(d[19401522]['geo'].buffer(.014))
 bruto=vuelta(bruto,.37).buffer(-.16).buffer(.16).simplify(.015)
 bruto=bruto.difference(d[19401591]['piso'].buffer(-.015))
 # Pasarela continua entre el quiosco y la entrada del tablón.
 bruto=vuelta(sh.union_all([bruto,quiosco.difference(recorte)]),.37).simplify(.018)
 # Suelo de los alcorques y suelo de la calle no se solapan.
 tierras=sh.union_all([oval(x,y,r-.105,s-.105,a)for x,y,r,s,a in (ABEDUL,JARDIN)])
 retiro=sh.union_all([rampa,lateral,caja,tierras])
 g=bruto.difference(retiro).simplify(.007)
 assert g.geom_type=='Polygon' and g.is_valid,(g.geom_type,sh.is_valid_reason(g))
 # El encuentro con el taller tenía una doble inflexión de unos 24 cm (V03).
 # Tomar las tangentes de ambos tramos, respetar el chaflán de la acera y la entrada del portal.
 anillo=A(g.exterior.coords)[:-1]
 a=int(np.argmin(np.sum((anillo-[-24.66,4.13])**2,axis=1)))
 b=int(np.argmin(np.sum((anillo-[-24.56,6.41])**2,axis=1)))
 assert a+6==b and abs(anillo[b+1,1]-11.923)<.01
 arranque=anillo[a];destino=anillo[b]*.832+anillo[b+1]*.168
 ta=arranque-anillo[a-1];tb=destino-anillo[b]
 cambio=spline(arranque,arranque+ta*.64,destino-tb*1.52,destino,n=22)
 cambio=A(eje(cambio).simplify(.0035).coords)
 rect=sh.Polygon(np.vstack([anillo[:a],cambio,anillo[b+1:]]),[h.coords for h in g.interiors])
 dif=rect.symmetric_difference(g)
 # El último tramo se subdivide sin desplazarlo. Descartar redondeo de doble precisión.
 assert rect.is_valid and dif.difference(sh.box(-24.8,4.08,-24.12,7.40)).area<1e-10 and dif.area<.56
 assert eje(anillo[b:b+2]).distance(sh.Point(destino))<1e-10
 assert abs(rect.distance(d[19401522]['geo'])-g.distance(d[19401522]['geo']))<.000001
 g=rect
 ramal=banda(GIRO[21:83],np.interp(np.arange(21,83),[21,43,59,68,82],[2.5,1.82,1.75,1.62,1.49]))
 calzada=vuelta(sh.union_all([via,curva,noroeste,ramal,final]),1.32).intersection(g)
 return dict(losa=g,rodada=calzada,ronda=eje(ronda),tierras=tierras,menu=vi,subida=i,plataforma=ref['inicio'])
def guardar_medidas():
 f=DAT/'llegada.json'
 q=medidas()
 save(f,{k:v.wkt if hasattr(v,'wkt')else v for k,v in q.items()})
@lru_cache(1)
def planta():
 f=DAT/'llegada.json'
 if not f.exists():guardar_medidas()
 m=read(f)
 return urbanizar({k:sh.from_wkt(v)if isinstance(v,str)else np.asarray(v)for k,v in m.items()})
def plano(path):
 g=planta()
 def dib(poly,tag,dr,pt,fn):
  poly(g['losa'],'#c9c4b8','#625448',2)
  poly(g['rodada'],'#908884','#7c736a',2)
  for a in (ABEDUL,JARDIN):
   poly(oval(*a),'#61754a','#7f6b49',3)
  for x,y,a,i in ESPERA:poly(af.rotate(sh.box(x-1.10,y-.34,x+1.10,y+.34),a),'#663622')
  for x,y,a,i in LUZ:poly(sh.Point(x,y).buffer(.18),'#25212d')
  for j,q in inventario().items():
   if q['tipo'] not in ('calle','acera','vias','estacion','arbol','mata') and q['geo'].intersects(g['losa']):poly(q['geo'],'#a67b61','#552c31')
  poly(eje(VIA),None,'#ffe9b7',2);poly(eje(GIRO),None,'#e1bd9c',2)
  for p,t in [((-8.12,1.97),'M01'),((-10.25,-8.29),'LLEGADA'),((3.22,-11.49),'PLAZA'),((-20.84,4.54),'OESTE'),((-4.24,-20.5),'RAMPA'),((-15.,-16.13),'CURVA')]:tag(p,t)
 esquema(path,zoom=(-39,-30,25,16),u=21,extra=dib)
def resumen_traza():
 g=planta()
 print(round(g['losa'].area,2),np.round(g['losa'].bounds,2),len(g['losa'].interiors))
 for i,a in inventario().items():
  if a['tipo'] in ('calle','vias','estacion'):continue
  p=a['geo'] if a['tipo']!='acera'else a['piso']
  if not p.is_empty and p.distance(g['losa'])<.38:print(i,a['tipo'],Path(a['path']).stem,round(p.intersection(g['losa']).area,3),round(p.distance(g['losa']),3))
if __name__=='__main__':resumen_traza();plano(Z/(sys.argv[1]+'.png'))
