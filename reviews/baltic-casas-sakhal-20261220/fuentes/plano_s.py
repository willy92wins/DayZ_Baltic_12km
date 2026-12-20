"""Planos a escala generados con la huella de colisión, el mobiliario y la marcha medida."""
from acceso_s import *
from html import escape
def croquis(c,traza):
 u=c.uid==U
 s=29 if u else 27
 def px(x,y):
  return (round(352+s*x,2),round(210-s*y,2))if u else (round(352+s*y,2),round(210+s*x,2))
 tx=['<svg xmlns="http://www.w3.org/2000/svg" width="704" height="606" viewBox="0 0 704 606" font-family="Segoe UI,Arial">',f'<title>{escape(c.d["localidad"])} · Recorrido del jugador</title>','<rect width="704" height="606" fill="#eeeae1"/>']
 def punto(v,r,co,li='none',ancho=1):
  x,y=px(*v);tx.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{co}" stroke="{li}" stroke-width="{ancho}"/>')
 def texto(x,y,valor,tam=15,color='#24362e',align='middle'):
  tx.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-weight="600" font-size="{tam}" fill="{color}">{escape(str(valor))}</text>')
 def forma2(g,co,li='none',lw=1,opacity=1,rayas=''):
  if g.is_empty:return
  if hasattr(g,'geoms'):
   for v in g.geoms:forma2(v,co,li,lw,opacity,rayas)
  elif isinstance(g,sh.Point):punto(g.coords[0],1,co)
  else:
   rs=[g.exterior,*g.interiors]if isinstance(g,sh.Polygon)else[g];seg=''
   for ring in rs:seg+='M'+' '.join('%s,%s'%px(*v)for v in ring.coords)+('Z'if ring.is_ring else'')
   tx.append(f'<path d="{seg}" fill="{co}" fill-rule="evenodd" stroke="{li}" stroke-width="{lw}" opacity="{opacity}" stroke-linejoin="round" stroke-linecap="round" {rayas}/>')
 for i in range(-16,17):
  forma2(sh.LineString([(-16,i),(16,i)]),'none','#d9d4c8',.7)
  forma2(sh.LineString([(i,-16),(i,16)]),'none','#d9d4c8',.7)
 for a,r,n in c.plantas.values():
  x,y=px(*a)
  if min(x,y)>-s*r and x<704+s*r and y<606+s*r:punto(a,r*s,'#bbc7aa','#9cab8b',.8)
 for v in c.vecinos.values():forma2(v,'#977c5f','#977c5f',1.8)
 forma2(c.planta,'#fffdfa','#c9bfb1',1)
 forma2(c.muros,'#394746','#394746',.55)
 forma2(c.muebles,'#91a39f','#788d8a',.6)
 for p in c.doors:
  if not p.humana:continue
  forma2(p.giro(),'#ebb86f','none',.0,.62)
  forma2(p.area,'none','#a36527',.8,1,'stroke-dasharray="2 2"')
  forma2(p.en(1),'#aa521f','#aa521f',1.)
 ruta=np.array(traza['puntos']);assert len(ruta)>=18
 f=sh.LineString(ruta)
 forma2(f,'none','#f8fbf8',6,.98)
 forma2(f,'none','#08735b',3.3,.99)
 for puerta in c.doors:
  if puerta.humana:punto(puerta.accion[::2],4,'#984516','#fffaf6',1.25)
 for pt,words,pad in [(ruta[0],'CALLE'if u else 'IDA Y VUELTA',25),(ruta[-1]if u else np.array(RUTAS[B][-1]),'PATIO'if u else 'GIRO',-16)]:
  xx,yy=px(*pt);punto(pt,6,'#095c47','#fffdfa',2);texto(xx,yy+pad,words,12)
 tx.append(f'<path d="M25 577 v7 h{s*2} v-7" fill="none" stroke="#394746" stroke-width="2"/>')
 texto(25+s,572,'2 m',13)
 tx.append('</svg>')
 return ''.join(tx).encode('utf-8')
def plan(vis):
 tr=read(E/vis/'traza.json')
 for a in tr['por_casa']:
  uid=a['id'];c=Casa(uid).patio()
  outdata(OUT/('Ust-Luga.svg'if uid==U else'Begunitsy.svg'),croquis(c,a['servidor']))
if __name__=='__main__':plan(sys.argv[1])
