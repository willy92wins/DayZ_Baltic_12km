"""Planos de los patios y las vías sobre las coordenadas del paquete. Sin servicios externos."""
from verificar_b import *
from trazar_b import dibujar
from html import escape
from PIL import Image,ImageDraw
from xml.etree import ElementTree as ET
def relieve(dest):
 # Norte arriba. Mismo registro por celda que el código de apoyo de las viviendas.
 with np.load(T/'datos/protecciones.npz')as a:
  water=a['situacion_agua']|(H<1.005)
 topo=ndi.gaussian_filter(np.maximum(H,1.),2.)
 sy,sx=np.gradient(topo);shade=np.clip((sx+sy)*10,-23,18)
 t=np.minimum(np.log1p(topo+1)/4.,1.)
 rgb=(np.array([237,235,213])-(t*t*1.18)[:,:,None]*[114,65,56]+shade[:,:,None])
 shal=ndi.distance_transform_edt(water)
 rgb[water]=np.array([170,203,209])-np.minimum(shal[water]/22.,1.)[:,None]*[44,25,19]
 img=Image.fromarray(np.clip(rgb,0,255).astype('uint8'))
 draw=ImageDraw.Draw(img)
 for n,color,an in [('pistas','#c7b694',1),('carreteras','#faf7ed',2),('principales','#b59876',4),('principales','#fff9ed',2),('tren','#667775',2)]:
  for q in ca.RED[n]:
   if len(q)>1:draw.line([(x/6,2047-y/6)for x,y in q],color,width=an,joint='curve')
 b=io.BytesIO();img.resize((1100,1100),Image.Resampling.LANCZOS).quantize(colors=144).save(b,'PNG',optimize=True)
 outdata(dest/'Mapa.png',b.getvalue())
def barrio(s,datos,fotos,verdes):
 viv=[i for i in datos if 'tipo'in i]
 cosas=[exterior(i)for i in datos if 'tipo'not in i and 'especie'not in i]
 lista=[casa(v)for v in viv]+[sh.LineString(v['acceso'])for v in viv]+[sh.Point(a[2][::2])for a in fotos]+cosas
 x,z,u,v=sh.total_bounds(lista)
 ancho,alto=960,676
 sc=min((ancho-122)/max(u-x,35),(alto-125)/max(v-z,33))
 origen=np.array([(u+x)/2,(v+z)/2])
 def px(p):return (np.array(p)-origen)*[sc,-sc]+[ancho/2,alto/2]
 frame=sh.box(*(origen-[ancho/2/sc,alto/2/sc]),*(origen+[ancho/2/sc,alto/2/sc]))
 out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{ancho}" height="{alto}" viewBox="0 0 {ancho} {alto}" font-family="Segoe UI, Arial" stroke-linecap="round" stroke-linejoin="round"><title>{escape(viv[0]["localidad"])} · Accesos</title><rect width="100%" height="100%" fill="#f3f1e4"/>']
 def linea(xy,co='none',edge='none',w=1,extra=''):
  st=' '.join(f'{a:.1f},{b:.1f}'for a,b in xy)
  out.append(f'<path d="M{st}" fill="{co}" stroke="{edge}" stroke-width="{w:.1f}" {extra}/>')
 def g(v,co='none',edge='none',w=1,extra=''):
  if v.is_empty:return
  if hasattr(v,'geoms'):
   for ele in v.geoms:g(ele,co,edge,w,extra)
  elif isinstance(v,sh.Polygon):linea(px(v.exterior.coords),co,edge,w,extra)
  elif isinstance(v,sh.LineString):linea(px(v.coords),co,edge,w,extra)
 def circulo(pt,rad,co,ex=''):
  a,b=pt;out.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{rad:.1f}" fill="{co}" {ex}/>')
 def texto(pt,label,co='#173e39',tam=19,extra=''):
  a,b=pt;out.append(f'<text x="{a:.1f}" y="{b:.1f}" text-anchor="middle" fill="{co}" font-size="{tam}" font-weight="600" {extra}>{escape(label)}</text>')
 for i in range(math.ceil(frame.bounds[0]/10),math.ceil(frame.bounds[2]/10)):
  g(sh.LineString([[10*i,frame.bounds[1]],[10*i,frame.bounds[3]]]),edge='#e4e6d9')
 for i in range(math.ceil(frame.bounds[1]/10),math.ceil(frame.bounds[3]/10)):
  g(sh.LineString([[frame.bounds[0],10*i],[frame.bounds[2],10*i]]),edge='#e4e6d9')
 for i,(tag,geo)in s.fijos.items():
  if not frame.intersects(geo) or s.row(i)['ids']==KASA:continue
  if tag in ('ferro','calzada','verde'):continue
  col=dict(ribera='#bfd9d9').get(tag,'#d7cdbb')
  g(geo.intersection(frame),col,'#b3ab94',1.25)
 for k,q in s.vias:
  if k not in ('caminos','pistas','carreteras','principales','tren'):continue
  q=q.intersection(frame)
  d={'caminos':1.9,'pistas':4.3,'carreteras':6.2,'principales':8.,'tren':3}[k]*sc
  g(q,edge='#b1ab95',w=d+2)
  g(q,edge=('#e2d2b0'if k in('caminos','pistas')else'#dcdcd5'),w=d)
  if k in ('tren','principales','carreteras'):g(q,edge='#8f8878'if k=='tren'else'#fffefa',w=2.3,extra='stroke-dasharray="9 13"')
 plantas,es,rad,tip=datos_plantas(verdes)
 for p,a,t in zip(px(plantas[:,::2]),rad,tip):
  if not(-18<p[0]<ancho+18 and -18<p[1]<alto+18):continue
  if t=='tronco':continue
  circulo(p,min(3.2,max(a[0],a[1]*.83))*sc,'#ced8b7'if t!='conifera'else'#b2c7af','opacity=".85"')
  circulo(p,min(4.,max(.85,a[0]*sc)), '#87a083')
 for f in cosas:g(f,'#9b7955','#805d43',1.)
 colores={'s':'#b45232','c':'#236567'}
 for d in viv:
  pts=px(d['acceso']);color=colores[d['tipo'][0]]
  linea(pts,edge='#fffdf9',w=8.5);linea(pts,edge=color,w=3.4,extra='stroke-dasharray="6 6"')
  circulo(pts[0],5,color)
  hu=casa(d);g(hu,color,'#fffdf9',2)
  f=instancia(d);g(sh.transform(f.muros,f.world),'#fffdf9','none',1,'opacity=".26"')
  a,b=px(hu.centroid.coords[0])
  circulo((a,b),13.3,color)
  texto((a,b+7),d['ref'][-1],'#fff',21)
  circulo(pts[-1],6.1,'#fffdf9',f'stroke="{color}" stroke-width="3"')
 for k,n,feet,target in fotos:
  p=px(feet[::2]);u=36*unidad(px(target[::2])-p)
  linea([p,p+u],edge='#263542',w=3)
  circulo(p,16,'#263542','stroke="white" stroke-width="2"')
  texto(p+[0,5],k[1:],'#fff',15)
 out.append('<g fill="#203932"><path d="M906 48L895 78L906 72L917 78Z"/></g>')
 texto((906,39),'N',tam=17)
 l=10 if sc<12 else 5
 out.append(f'<rect x="22" y="{alto-64}" width="{l*sc+40}" height="47" rx="8" fill="#fffffa" opacity=".92"/>')
 texto((42+sc*l/2,alto-43),str(l)+' m',tam=16)
 linea([[42,alto-36],[42,alto-30],[42+sc*l,alto-30],[42+sc*l,alto-36]],edge='#173e39',w=2.65)
 out.append('</svg>');result=''.join(out).encode();ET.fromstring(result)
 return result
def planta(tipo,toma=None):
 c=prototipo(tipo)
 ext=11 if tipo.endswith('201')else 10
 proyecto=ruta(tipo)
 b=dibujar(c,ext,[proyecto]).decode()
 sc=500./ext
 # Ajustar al perímetro pisable, incluidos los dos rellanos.
 coords=np.vstack([sh.get_coordinates(x)for x in [c.muros,c.muebles,c.planta]]+[np.array(proyecto)])
 xy=560+coords*[sc,-sc]
 a,bajo=xy.min(0)-.86*sc;w,h=np.ptp(xy,axis=0)+1.72*sc
 w,h=math.ceil(w),math.ceil(h)
 s=b.replace('width="1120" height="1120" viewBox="0 0 1120 1120"',f'width="{2*w}" height="{2*h}" viewBox="{a:.2f} {bajo:.2f} {w} {h}"',1)
 s=re.sub('<text [^>]+>[-0-9]+</text>','',s).replace('font-size="15"','font-size="19" font-weight="700"').replace('stroke-width="2">P','stroke-width="4">P')
 q0=560+np.array(proyecto[0])*[sc,-sc]
 extra=f'<circle cx="{q0[0]:.1f}" cy="{q0[1]:.1f}" r="8" fill="#225a35" stroke="white" stroke-width="2"/>'
 if toma is not None:
  pts=560+np.array(toma)*[sc,-sc]
  puntos=' '.join(f'{a:.1f},{b:.1f}'for a,b in pts)
  extra+=f'<polyline points="{puntos}" fill="none" stroke="#034ea0" stroke-width="4.3" stroke-linecap="round" stroke-linejoin="round"/>'
 s=s.replace('</svg>',extra+'</svg>').encode()
 ET.fromstring(s)
 return s
def planos(nativo,destino):
 root=T/nativo;w=cargar_w(nativo);cam=read(root/'camaras.json')
 assert cam['mundo']==code(w.buf)
 lista=read(root/'registro.json')+read(root/'ajustes.json')
 path=T/destino;obtener=filas(w,lista);relieve(path)
 for k in BARRIO:
  s=Solar(k);datos=[d for d in lista if d['k']==k]
  fotos=[q for q,info in zip(cam['filas'],cam['datos'])if info['sector']==k]
  assert fotos
  outdata(path/'Planos'/(k+'.svg'),barrio(s,datos,fotos,obtener(k)))
 for tipo in TIPOS:
  outdata(path/'Planos'/(tipo+'.svg'),planta(tipo))
 print('Planos por localidad',len(BARRIO),'por tipo',len(TIPOS),flush=True)
if __name__=='__main__':planos(*sys.argv[1:])
