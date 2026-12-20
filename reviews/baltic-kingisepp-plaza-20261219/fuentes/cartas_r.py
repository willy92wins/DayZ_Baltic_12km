"""Dos plantas a escala para situar las fotografías. Coordenadas de lectura en metros del ODOL."""
import plaza as pk
from cotas_r import *
from traza_r import caminos,manzanas
from paseo_r import curvas
from camaras_r import miradores
from html import escape
VISTA={'K01':(-33,-40.9375,45,20),'K02':(-30,-22.875,30,24)}
COLORES={'plaza':'#b8b195','placa':'#eadbbe','edificio':'#8c8772','pared':'#282e2a','obst':'#835139'}
def dibujar(k,obra,datos,D,W,vias,plantas):
 solar=k=='K01'
 a,b,c,d=VISTA[k];sc=640/(c-a)
 assert abs((d-b)*sc-500)<.001
 zona=sh.box(a,b,c,d)
 items=[];add=items.append
 def xy(p):
  x,y=p[:2];return (x-a)*sc,(d-y)*sc
 def pt(q):return ' '.join('%.1f,%.1f'%xy(p)for p in q)
 def color(g,tinta,perfil='none',ancho=1,tol=.045):
  for o in sh.get_parts(g.intersection(zona).simplify(tol)):
   if o.geom_type!='Polygon'or o.area<.013:continue
   tr=''.join('M'+pt(i.coords)+'Z'for i in [o.exterior]+list(o.interiors))
   add(f'<path d="{tr}" fill="{tinta}" stroke="{perfil}" fill-rule="evenodd" stroke-width="{ancho}"/>')
 def linea(q,color,ancho,extra=''):
  add(f'<polyline points="{pt(q)}" fill="none" stroke="{color}" stroke-width="{ancho}" {extra}/>')
 def texto(x,y,n,s=15,cl='#303c32',back='#c2c8a9'):
  u,v=xy([x,y])
  add(f'<text x="{u:.1f}" y="{v:.1f}" font-size="{s}" fill="{cl}" font-weight="650" stroke="{back}" stroke-width="4" paint-order="stroke" text-anchor="middle">{escape(n)}</text>')
 add('<rect width="640" height="500" fill="#c2c8a9"/>')
 # Parcelas de los edificios contiguos y arbolado real, con los traslados aplicados.
 for o in datos['plan']:
  g=localiza(k,sh.from_wkb(o['vis']))
  if g.intersects(zona):color(g,'#9b957d','#716d5f')
 for i,p,r,n in plantas:
  t=taller(k,p)
  if not zona.contains(sh.Point(t)):continue
  x,y=xy(t)
  add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{max(r,.45)*sc:.1f}" fill="#789165" stroke="#647656" opacity=".8"/><circle cx="{x:.2f}" cy="{y:.2f}" r="2" fill="#4a6047"/>')
 caminos_locales=[(taller(k,senda()),1.75)]+list(ramales()['K03'if solar else'K04'])+[(curvas(q),z)for q,z in caminos('K03'if solar else'K04')]
 for pts,span in caminos_locales:
  color(sh.LineString(pts).buffer(span),'#bea47a')
 if solar:color(localiza(k,huella('pavement')),'#717975')
 else:color(localiza(k,huella('rail')),'#a49478')
 color(manzanas(k),COLORES['plaza'])
 for name,q in W.items():
  g=localiza(k,unir(q))
  if not g.intersects(zona):continue
  if name.startswith('19'):
   color(g,'#717975'if solar else'#aba58d','none' if solar else'#505952',.8)
  elif name.startswith(k):color(g,COLORES['edificio'],'#595848',1)
  else:color(g,COLORES['placa'],'#958b72',.8)
 if not solar:
  # Eje en la zona de carga de la vía, representado con un tramado de referencia.
  linea([[-26,-10.83],[26,-10.83]],'#817864',24,'stroke-dasharray="3 5" stroke-linecap="butt"')
  for y in (-10.13,-11.53):linea([[-26,y],[26,y]],'#484f48',2.2)
 for g,q in D.items():
  if g.startswith('19'):continue
  loc=taller(k,q[:,:,:2]);z=q[:,:,2]-POSE[k][2]
  sel=(z.max(1)>.229)&(z.min(1)<2.80)&(np.max(abs(loc),axis=(1,2))<36.)
  if not np.any(sel):continue
  col=COLORES['pared' if g.startswith(k)else'obst']
  color(unir(loc[sel]),col,col,1.3,.018)
 # Las franjas siguen los itinerarios probados por proyección en las caras de paso y colisión.
 for grosor,tinta in [(5,'#c7dfd0'),(2.8,'#066962')]:
  for n,m,pts in vias:
   if n!=k:continue
   q=sh.LineString(pts).simplify(.03)
   linea(q.coords,tinta,grosor)
 if solar:
  texto(-5.4,3.8,'Mercado',18,'#fff6dc','#776e5b')
  texto(1.,-12.5,'Plaza',16,'#fcf5e3','#66716d')
  texto(-3.,14.7,'Ribera')
  texto(-8.,-22.,'Tiendas',15,'#2f332a','#bcb299')
  texto(10.6,-21.5,'Parada',15,'#2f332a','#bcb299')
  texto(20.,-26.,'Casa',14,'#323a30','#bcb299')
  texto(11.6,-28.71,'Pozo',14)
  from contencion_r import orilla
  z0,b0,_=orilla()
  linea(z0+.116*b0,'#383d35',2.55)
  texto(-21.,4.7,'Descarga')
 else:
  texto(4.5,2.4,'Almacén',17,'#fff6dc','#776e5b')
  texto(6.7,16.3,'Patio')
  texto(7.5,6.65,'Cobertizo',14,'#413b2b','#eadbbe')
  texto(0,-8.69,'Andén',14,'#313b37','#ccc4a8')
  texto(0,-14.5,'Vía',16,'#343c31','#c1b292')
  texto(-19,4.7,'Rampa sur',14)
  texto(18.3,4.7,'Rampa norte',14)
 # Norte local obtenido con dos puntos de coordenadas del mundo. Barra de 10 m.
 norte=taller(k,np.array(POSE[k][0])+np.array([0.,1.]))
 grado=float(np.degrees(np.arctan2(norte[0],norte[1])))
 add(f'<g transform="translate(587,54) rotate({grado:.2f})"><path d="M0 -15L-8 12L0 6L8 12Z" fill="#293d37" stroke="#e6ead1" stroke-width="1.25"/><text y="-21" font-size="15" font-weight="800" text-anchor="middle" fill="#273832" transform="rotate({-grado:.2f} 0 -26)">N</text></g>')
 add(f'<rect x="14" y="448" width="{sc*10+39:.1f}" height="43" fill="#d2d7bd" fill-opacity=".92" rx="3"/><path d="M24 459v6h{sc*10:.1f}v-6 m-{5*sc:.1f},0v6" stroke="#34453e" fill="none" stroke-width="2.5"/><text x="24" y="485" fill="#34453e" font-size="15">0</text><text x="{24+10*sc:.1f}" y="485" text-anchor="end" fill="#34453e" font-size="15">10 m</text>')
 pins={}
 for i,(l,tit,p,q)in enumerate(miradores(),1):
  if l!=k:continue
  idx='V%02d'%i
  x,y=xy(p);dx,dy=xy(q)
  assert min(x,640-x,y,500-y)>18
  theta=float(np.degrees(np.arctan2(dy-y,dx-x)))
  add(f'<g transform="translate({x:.1f},{y:.1f}) rotate({theta:.1f})"><path d="M0 0 L40 -16 A44 44 0 0 1 40 16 Z" fill="#ffcf73" opacity=".67"/><path d="M0 0 L41 0" fill="none" stroke="#9d471c" stroke-width="2"/></g>')
  pins[idx]=dict(x=x/6.4,y=y/5,local=p,destino=q[:2],titulo=tit)
 return dict(dibujo=''.join(items),pines=pins,metros=[a,b,c,d],norte=grado,pasos=sum(t==k for t,n,c in vias))
def planos(obra):
 v=read(obra/'obra.json');D,W=pistas(obra)
 vias=[]
 for nom in ('recorridos','vereda','paseo'):
  r=read(obra/(nom+'.json'))
  assert r['geometria']==v['geometria']
  vias.extend((q.get('sitio','K01'),q['ruta'],q.get('camino',q.get('puntos')))for q in r['rutas'])
 assert len(vias)==27
 ar=arbustos()
 p={k:dibujar(k,obra,v,D,W,vias,ar)for k in KM}
 save(obra/'plantas.json',dict(geometria=v['geometria'],mapas=p))
 for n,u in p.items():print(n,u['pasos'],len(u['pines']),len(u['dibujo']))
if __name__=='__main__':planos(pk.T/sys.argv[1])
