"""Plantillas de encaje para modelar sin mover el barrio. Metros, Y vertical y frente en −Z."""
from calles_z import *
from xml.sax.saxutils import escape
TIT={
 'G':('Casa de servicios del parque','Gátchina',9.4,2.4,1.35,
 'Un edificio de barrio con porche. En la planta baja funcionan correos y una pequeña oficina de atención. Arriba quedan el archivo y la vivienda del conserje. El reloj ya pertenece a la estación de Moskovski. Aquí el rasgo reconocible será un pórtico bajo de ladrillo revocado, con una banda de ventanas sobre el acceso.',
 'Desde los juegos se debe ver un zaguán iluminado al fondo. Hacer una galería cubierta de unos 2,3 m de profundidad dentro de la huella y dejar paso público al patio trasero sin atravesar el mostrador. Separar el vestíbulo de la escalera. Hay que poder subir a la primera planta y asomarse al parque.',
 'Zócalo de granito oscuro, enfoscado ocre lavado, dinteles de ladrillo, chapa verde grisácea en faldones sencillos. Variar juntas y vierteaguas. Usar desconchones en los pies de los pilares, un tablón municipal y buzones de latón. Los daños se concentran donde entra agua. Evitar la ruina uniforme.',
 'El fondo cae hacia el norte. Hacer un zócalo continuo y resolver la salida posterior con una rampa de obra en el propio edificio. No invadir las dos pistas laterales ni la alameda.'),
 'L':('Mercado cubierto de Luga','Luga',8.7,3.8,4.35,
 'Una nave de madera reparada por fases, sobre zócalo de ladrillo y con cerchas metálicas a la vista. El lucernario longitudinal, con dos paños remendados de chapa, permite reconocer el mercado desde el puente. Evitar el aspecto de supermercado urbano.',
 'Entrada pública al sur. Disponer dos hileras de mostradores incompletos a los lados de una calle central de al menos 3 m. Reservar un cuarto de frío y una oficina de pesaje en la mitad trasera. El portón de carga queda desplazado al este. Hacer una conexión a pie entre ambas puertas y mantener libres el giro y la zona de bultos.',
 'Teja oscura o chapa galvanizada mate, tablas de tres tonos, rejillas, báscula de plataforma, papel encerado, cajas sin fruta fresca y manchas de sal. Que la luz lateral llegue a los pasillos. Numeración cirílica sencilla, sin marcas comerciales.',
 'El piso queda por encima de la grava de la plaza. Integrar la pendiente de entrada en la nave para que no haya bordillo. El portón trasero necesita 4,35 m de luz y altura libre recomendada de 4,1 m. La llegada se hace por el norte. No poner un muelle elevado en el carril.'),
 'N':('Lonja de los canteros','Nóvgorod',10.8,2.6,2.4,
 'Una casa gremial de piedra clara con soportales profundos, taller a ras de calle y pequeña sala alta. El hastial de un extremo y las tres arcadas dan identidad a la plaza. Un ala de taller de menor altura recoge la silueta de las casas del fondo.',
 'Ensachar la arcada del acceso. Abrir la planta baja hacia el pozo sin encerrar la plaza. Conectar el vestíbulo con el patio de cantería mediante un pasaje en diagonal, de al menos 2,2 m libres. Colocar la escalera de la sala en el lateral y conservar el paso de carros por la puerta posterior.',
 'Sillería local con juntas irregulares, encalado en los paños altos y madera ennegrecida en las cerchas. Guardapolvos, pavimento gastado en las jambas y una arcada reparada con ladrillo. Incluir útiles de restauración y plantillas de piedra junto al banco interior.',
 'El terreno está casi a nivel. Resolver los cuatro centímetros restantes con una transición continua y evitar una plataforma perimetral. La esquina cercana al pozo y las dos salidas al patio deben quedar limpias.')}
def datos(k):
 r=encargo(k);d=r.ficha();ti,pob,h,pr,sv,*_=TIT[k]
 d.update(nombre=ti,ciudad=pob,altura_propuesta=h,referencia_terreno=A['alturas'],eje_este=r.r[0],eje_fondo=r.r[1],unidad='m',sistema='Y vertical. Frente local hacia -Z. Centro del suelo acabado local en (0,0,0). Giro horario desde el norte del eje local +Z.',
  origen=[r.p[0],r.cota,r.p[1]],cotas_esquinas=elev(d['huella']),soleras=[])
 for j,(a,b)in enumerate(r.accesos):
  inicio=(a-r.p)@r.r.T
  ancho=(pr,sv)[j]
  muestra=[a+r.r[0]*t for t in np.linspace(-ancho/2,ancho/2,7)]
  nivel=elev(muestra);ajuste=float(r.cota-elev(a))
  d['soleras'].append(dict(nombre=('plaza','servicio')[j],centro=[inicio[0],-ajuste,inicio[1]],ancho=ancho,intervalo=[float(nivel.min()-r.cota),float(nivel.max()-r.cota)],desnivel=ajuste,aproximacion=np.array([(p-r.p)@r.r.T for p in (a,b)])))
 return d
def malla_guia(k):
 # Misma diagonal noroeste–sureste que el terreno. Verificar el baricentro de cada triángulo.
 r=encargo(k);cen=np.round(r.p/6).astype(int);lines=['# Referencia de replanteo en metros, Y arriba. No exportar esta guia dentro del modelo.', 'mtllib Solar.mtl']
 ind=0;cnt=0
 def pieza(nombre,pts,caras):
  nonlocal ind
  lines.extend(['o '+nombre,'usemtl '+nombre])
  for x,y,z in pts:lines.append('v %.6f %.6f %.6f'%(x,y,z))
  for cara in caras:lines.append('f '+' '.join(str(ind+q+1)for q in cara))
  ind+=len(pts)
 n=9
 v=[];tr=[]
 for j in range(n):
  for i in range(n):
   xz=(cen+[i-n//2,n//2-j])*6.
   u,dz=(xz-r.p)@r.r.T
   v.append([u,elev(xz)-r.cota,dz])
   if i*j:
    b=j*n+i;tr.extend([(b-n-1,b-n,b),(b-n-1,b,b-1)])
 for face in tr:
  q0=np.array([v[j]for j in face]).mean(0);assert abs(elev(r.p+q0[::2]@r.r)-r.cota-q0[1])<.000012
 pieza('Terreno',v,tr)
 def caja(name,w,l,y,u=0.,v0=0.):
  pieza(name,[(u-w/2,y,v0+l/2),(u+w/2,y,v0+l/2),(u+w/2,y,v0-l/2),(u-w/2,y,v0-l/2)],[(0,1,2),(0,2,3)])
 caja('Suelo',r.w,r.l,0.)
 for j,f in enumerate(datos(k)['soleras']):
  u,y,zz=f['centro']
  caja(('Plaza','Servicio')[j],f['ancho'],.25,y+.008,u,zz)
 return '\n'.join(lines)+'\n'
def material():
 return ''.join('newmtl '+n+'\nKd '+c+'\nd 1.0\n\n'for n,c in [('Terreno','0.49 0.53 0.33'),('Suelo','0.76 0.59 0.31'),('Plaza','0.62 0.21 0.10'),('Servicio','0.15 0.37 0.54')])
def f(v):return ('%.3f'%v).replace('.',',')
def linea(a):return ' / '.join(f(x)for x in a)
def brief(k):
 d=datos(k);ti,pob,h,pr,sv,texto,rec,mat,detalle=TIT[k]
 puertas=[]
 for j,ac in enumerate(d['soleras']):
  u,v,w=ac['centro'];l=d['accesos'][j][0];tn=ac['nombre']
  puertas.append(f"| {tn.capitalize()} | {f(u)} | {f(w)} | {f(ac['ancho'])} | {f(v)} | {linea(l)} |")
 return f"""# {d['ref']} · {ti}

{pob} · Baltic · Modelo por encargar

{texto}

## Dimensiones de proyecto

La envolvente máxima, incluidos aleros, porches, rampa y escalones, es de **{d['ancho']:g} × {d['fondo']:g} m**. La fachada ocupa el lado largo. Dejar libres los {f(d['retiro'])} m de resguardo alrededor. La altura propuesta a cumbrera es {f(h)} m sobre el suelo interior.

El origen del modelo es el centro de la planta terminada. Usar metros, +Y vertical y fachada hacia −Z. La esquina del frente a la izquierda según se mira desde la plaza tiene X local negativa. Mirando el plano desde arriba, girar {abs(d['giro']):g}° en sentido antihorario desde la orientación de partida. En el mapa, el centro de planta X / Y / Z es {linea(d['origen'])}. El vector exterior de la fachada X / Z es {linea(d['frente'])}. El origen indicado es de diseño. Compensar el centro de caja del modelo antes de escribir la matriz del mundo.

| Entrada | X local | Z local | Luz libre | Y terreno local | Contacto mundial X / Y / Z |
|---|---:|---:|---:|---:|---|
{chr(10).join(puertas)}

Los valores de Y de la tabla indican la tierra junto a la línea exterior. El interior queda en Y local 0. Las dos franjas coloreadas del OBJ marcan los accesos. En Solar.json se registra también el desnivel entre ambas jambas.

## Recorrido y apoyos

{rec}

{detalle}

Las cotas del terreno bajo la huella van de {f(d['min'])} a {f(d['max'])} m. El zócalo debe llegar por debajo del punto más bajo. No cambiar las cotas del mapa ni trasladar objetos de la plaza.

## Material y silueta

{mat}

Priorizar materiales instalados del juego cuando encajen. Modelar con pocos polígonos y reservar la geometría pequeña para las zonas de paso y los cambios de silueta. Cuidar el tamaño de las texturas en jambas, arcos y esquinas. Mantener el interior recorrible al cambiar de nivel de detalle.

## Material de entrega

- Solar.obj y Solar.mtl son una guía métrica del terreno real y la planta, con Y vertical. No incorporar la guía al edificio exportado.
- Solar.json fija las cuatro esquinas, ejes y entradas. Los puntos se expresan en metros.
- Entregar modelo editable, materiales propios y versión de juego con suelo transitable, colisión, sombras y distancias de detalle. Identificar con claridad las dos entradas y entregar una vista de fachada, una lateral y otra desde dentro.
- La instalación del edificio y la malla de navegación quedan para la integración posterior.
"""
def entregar(dest):
 for k in K:
  d=datos(k);root=dest/d['ref'];save(root/'Solar.json',d)
  for n,b in [('Solar.obj',malla_guia(k)),('Solar.mtl',material()),('Encargo.md',brief(k))]:
   outdata(root/n,b.encode('utf8'))
  print(d['ref'],d['origen'],np.round(d['frente'],4),np.round([a['desnivel']for a in d['soleras']],3))
if __name__=='__main__':entregar(OUT/'Solares')
