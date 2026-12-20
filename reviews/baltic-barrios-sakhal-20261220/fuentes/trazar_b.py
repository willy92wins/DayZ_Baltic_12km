"""Croquis privados de la zona de paso en coordenadas del solar. Lectura desde el norte local."""
from vivienda_b import *
def dibujar(c,ext=10,lineas=(),shots=()):
 res=1120;s=500/ext
 def xy(a,b):return round(560+a*s,1),round(560-b*s,1)
 out=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="1120" viewBox="0 0 1120 1120" font-family="Segoe UI,Arial" font-size="16"><rect width="1120" height="1120" fill="#efe9d4"/>']
 def put(x,y,txt,color,size=15):
  a,b=xy(x,y);out.append(f'<text x="{a}" y="{b}" font-size="{size}" fill="{color}" text-anchor="middle" paint-order="stroke" stroke="#f8f6e5" stroke-width="2">{txt}</text>')
 def punto(x,y,r,co):
  a,b=xy(x,y);out.append(f'<circle cx="{a}" cy="{b}" r="{r}" fill="{co}"/>')
 def pintar(g,co,li='none',ancho=1,opacity=1):
  if not g.is_empty:
   if hasattr(g,'geoms'):
    for v in g.geoms:pintar(v,co,li,ancho,opacity)
   elif isinstance(g,sh.Point):punto(g.x,g.y,2,co)
   else:
    rings=[g.exterior,*g.interiors]if isinstance(g,sh.Polygon)else[g];seg=''
    for ring in rings:seg+='M'+' '.join('%s,%s'%xy(*v)for v in ring.coords)+('Z'if ring.is_ring else'')
    out.append(f'<path d="{seg}" fill="{co}" fill-rule="evenodd" stroke="{li}" stroke-width="{ancho}" opacity="{opacity}"/>')
 pintar(c.planta,'#fffdf9')
 for j in range(-ext,ext+1,2 if ext>11 else 1):
  k='#92ac9b'if j==0 else '#b7c8b3'
  for a in [np.array([[-ext,j],[ext,j]]),np.array([[j,-ext],[j,ext]])]:pintar(sh.LineString(a),'none',k,.8)
  put(j,ext+.04*ext,str(j),'#213429');put(-ext-.056*ext,j,str(j),'#213429')
 for i,(p,r,n)in c.plantas.items():
  if max(abs(p))<ext+.46:punto(*p,max(2,r*s),'#64875e')
 for u,v in c.vecinos.items():
  pintar(v,'#9b7955','#897349')
  if ext>12 and not v.is_empty:put(*v.centroid.coords[0],str(u)[-4:],'#622d15',13)
 pintar(c.muros,'#293b3c');pintar(c.muebles,'#758b8a')
 for p in c.doors:
  if not p.humana:continue
  pintar(p.giro(),'#e59b49','none',1,.4)
  pintar(p.area,'none','#a74e39',1.25)
  pintar(p.en(1),'#aa4b20')
 for n,li in enumerate(lineas):
  g=sh.LineString(li)
  pintar(g.buffer(.30),'#a6c587','none',1,.55);pintar(g,'none','#225a35',3)
 for p in c.doors:
  if p.humana:put(*p.accion[::2],'P'+str(p.i),'#8f300f')
 for k,pos,at in shots:
  pintar(sh.LineString([pos,at]),'none','#3342a4',1.6);punto(*pos,6,'#283697');put(pos[0],pos[1]+.3,k,'#243395')
 out.append('</svg>')
 return ''.join(out).encode()
if __name__=='__main__':
 import traceback
 for tipo in FAMILIAS:
  try:
   c=prototipo(tipo)
   print(tipo,'móviles',c.moviles,'otros',[(p.i,round(p.luz,2))for p in c.doors if not p.humana],'G',np.array(c.f.aabb('G')[:,1]).round(2),'W',collections.Counter(np.round(c.f.v['W'][:,1],2).tolist()).most_common(3),'extras',[(p.i,round(p.giro().intersection(c.muebles).area,3))for p in c.doors if p.humana and p.giro().intersects(c.muebles)])
   outdata(T/f'planos/{tipo}.svg',dibujar(c,9))
  except Exception as e:print(tipo,traceback.format_exc().strip().splitlines()[-3:])
