"""Croquis a escala de las 27 trazas sobre la ocupación local del WRP. El norte está arriba."""
from pasaje16 import *
import html
def croquis(ev,sitio,objetivo):
 l=ev.l
 def norte(p):return np.asarray(p)@l.g
 def giro(g):return sh.transform(g,norte)
 senderos=[giro(trazado(l.i,j))for j in range(len(PASOS[l.i]))]
 assert len(senderos)==len(sitio['pasos'])
 for via,check in zip(senderos,sitio['pasos']):
  assert abs(via.length-check['largo_m'])<.08
  assert np.linalg.norm(np.array(via.coords[-1])-norte(check['fin']))<.002
 origen=np.array(objetivo)[::2]-l.o
 v=sh.union_all([*senderos,sh.Point(0,0).buffer(4.0),giro(ev.geos[ev.nuevo]),sh.Point(origen)])
 iz,ab,de,ar=v.bounds
 escala=min(1030/(de-iz+3.1),506/(ar-ab+3.1))
 medio=np.array([(iz+de)*.5,(ab+ar)*.5])
 clip=sh.box(*(medio-np.array([670,315])/escala),*(medio+np.array([670,315])/escala))
 def pos(p):return ((np.asarray(p)-medio)*[escala,-escala]+[620,318]).round(2)
 def t(p):
  x,y=pos(p);return f'{x:g} {y:g}'
 def ruta(g):
  if g.is_empty:return ''
  if hasattr(g,'geoms'):return ''.join(ruta(h)for h in g.geoms)
  if g.geom_type=='Polygon':return ruta(g.exterior)+''.join(ruta(i)for i in g.interiors)
  if g.geom_type in ('LineString','LinearRing'):
   return 'M'+' '.join(t(p)for p in g.coords)+('Z' if g.is_closed else '')
  return ''
 partes=['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720" font-family="Segoe UI,Arial,sans-serif">','<title>'+html.escape(l.d['localidad'])+' · Croquis de accesos</title>','<rect width="1280" height="720" fill="#e9e9dc"/>']
 def trazo(g,color='none',s='none',w=1,pat=''):
  if g.is_empty or not g.intersects(clip):return
  v=ruta(g.intersection(clip).simplify(.018))
  if v:partes.append(f'<path d="{v}" fill="{color}" stroke="{s}" stroke-width="{w:.2f}" fill-rule="evenodd" stroke-linejoin="round" stroke-linecap="round" {pat}/>')
 for i in range(2):
  a,b=clip.bounds[i],clip.bounds[2+i]
  for k in range(math.floor(a/2.),math.ceil(b/2.)+1):
   p=np.array([[k*2.,-120],[k*2.,120]])
   trazo(sh.LineString(p if i==0 else p[:,::-1]),s='#d5d9c9')
 for nom,h in l.red.items():
  g=giro(h)
  if nom=='tren':
   trazo(g,s='#999784',w=escala*1.72,pat='stroke-dasharray="3,10"')
   trazo(g,s='#666a5e',w=escala*1.25)
   trazo(g,s='#c9cabb',w=escala*.95)
  elif nom in ('pistas','caminos','senderos','principales','carreteras'):
   trazo(g,s='#c5b89f',w=escala*{'pistas':4.,'caminos':2.35,'senderos':1.26,'principales':7.2,'carreteras':5.4}[nom])
   trazo(g,s='#988c72',w=1.5,pat='stroke-dasharray="10,8"')
  elif nom.startswith('acceso'):
   trazo(g,s='#b39874',w=4,pat='stroke-dasharray="11,8"')
 for uid,gg in ev.geos.items():
  if uid in ev.titulares or uid==ev.nuevo:continue
  trazo(giro(gg.buffer(.07)),'#92958c','#777d73',1.2)
 for uid,(xy,r) in ev.plantas.items():
  a=norte(xy)
  if not clip.covers(sh.Point(a)):continue
  p=sh.Point(a)
  trazo(p.buffer(max(.11,r),quad_segs=7),'#548463' if uid>=19402941 else '#adc3a0','#6c9371',.9)
 for uid in sorted(ev.titulares|{ev.nuevo}):
  if uid in ev.geos:
   trazo(giro(ev.geos[uid].buffer(.045)),'#252e29'if uid in ev.titulares else'#83694b')
 for j,g in enumerate(senderos):
  w=PASOS[l.i][j][0];trazo(g.buffer(min(w*.5,.375)),'#ecc587')
  trazo(g,s='#be4c24',w=4)
  for b in [g.coords[0],g.coords[-1]]:
   x,y=pos(b)
   partes.append(f'<circle cx="{x}" cy="{y}" r="5.8" fill="#f3f1e7" stroke="#be4c24" stroke-width="3"/>')
 x,y=pos(origen)
 partes.append(f'<circle cx="{x}" cy="{y}" r="10" fill="#21382f" stroke="#fff9ee" stroke-width="3"/>')
 longitud=2 if escala>39 else 5
 partes.append(f'<rect x="0" y="630" width="1280" height="90" fill="#1e382e"/><g fill="#fffdf3" font-size="24"><text x="34" y="683">{html.escape(l.d["localidad"])}</text><text x="370" y="683" font-weight="600">X {objetivo[0]:.1f}  ·  Z {objetivo[2]:.1f}</text><text x="770" y="683" fill="#f8cb88">Paso a pie</text><path d="M732 676h22" stroke="#ee9153" stroke-width="6"/><path d="M995 660v12h{longitud*escala:.1f}v-12" fill="none" stroke="#fffdf3" stroke-width="3"/><text x="995" y="704" font-size="21">{longitud} m</text></g>')
 partes.append('<circle cx="1214" cy="68" r="44" fill="#fffdf0"/><path d="M1214 34l-15 39 15-6 15 6z" fill="#1e382e"/><text x="1206" y="96" font-size="22" font-weight="600" fill="#1e382e">N</text></svg>')
 return ''.join(partes).encode()
def hacer(nativo,caja):
 ev=Evaluar(nativo);acc=read(T/nativo/'accesos.json');m=read(T/caja/MAN)
 assert acc['mundo']==m['mundo']==code(ev.w.buf)
 for i,d in enumerate(acc['puntos'],1):
  ev.cargar(i)
  doc=croquis(ev,d,m['oficios'][i-1]['centro'])
  outdata(OUT/f'Accesos/E{i:02}.svg',doc);print(i,len(doc),flush=True)
if __name__=='__main__':hacer(*sys.argv[1:])
