"""Plantas a escala a partir del mundo compilado. Los rumbos de cámara se superponen en el visor."""
from registro_hitos import *
import math,html
CUADROS={'B01':(5717.5,8129.0,94.),'U01':(3031.,8599.8,94.),'U02':(3155.4,8810.4,90.)}
HIST={'B01':'V58','U01':'V53','U02':'V59'}
def solares():
 b=ROOT/'outputs/Baltic-Poblacion'
 v=b/'Baltic-Visitas.json'
 assert sha(v)==BASE['material_entrega'][v.name]['sha256']
 a=read(v)['B']
 assert BASE['mapa']==a['mapa']
 rec={}
 for s,k in HIST.items():
  t,=[u for u in a['tomas']if u['id']==k]
  n='fotos/'+k+'.jpg';q=(b/n).read_bytes()
  assert k in LOTES[s]['fotos'] and code(q)==t['sha']==BASE['material_entrega'][n]['sha256']
  put(OUT/'Antes'/(k+'.jpg'),q)
  rec[k]=dict(titulo=t['nombre'],zona=s,mapa=a['mapa'],mundo=a['mundo'],run=a['run'],pies=t['feet'],foco=t['target'],real=t['real'],sha256=t['sha'])
 save(E/'solares.json',rec)
 return rec
def lomas(w,foot):
 a,b,c,d=foot.bounds
 rangos=[np.arange(math.floor(x/6)*6,math.ceil(y/6)*6+1,6.)for x,y in [(a,c),(b,d)]]
 x,y=np.meshgrid(*rangos);p=np.stack((x,y),axis=2)
 t=np.stack([p[:-1,:-1],p[1:,:-1],p[:-1,1:],p[1:,1:]],2).reshape(-1,4,2)[:,[[0,1,2],[1,2,3]]].reshape(-1,3,2)
 h=coords(w.h,t)
 def bajo(cota):
  mask=h<=cota
  if not mask.any():return sh.Polygon()
  polys=list(sh.polygons(t[mask.all(1)]))
  for j in np.flatnonzero(mask.any(1)&~mask.all(1)):
   tri=t[j];v=h[j];pts=[]
   for i in range(3):
    r=(i+1)%3
    if mask[j,i]:pts.append(tri[i])
    if mask[j,i]!=mask[j,r]:pts.append(tri[i]+(tri[r]-tri[i])*(cota-v[i])/(v[r]-v[i]))
   if len(pts)>=3:polys.append(sh.Polygon(pts))
  return sh.union_all(polys,grid_size=.003).intersection(foot).simplify(.04)
 return [(i,bajo(i))for i in np.r_[np.arange(np.ceil(h.min()),np.floor(h.max())+.1),1.45] if h.min()<i<h.max()]
def plano_local(k,w,items):
 v=actual(k,w,items)
 cx,cz,width=CUADROS[k]
 alto=width*3/4;sc=640/width
 rect=sh.box(cx-width/2,cz-alto/2,cx+width/2,cz+alto/2)
 def point(q):return '%.1f,%.1f'%((q[0]-cx)*sc+320,(cz-q[1])*sc+240)
 def forma(g):
  if g.is_empty:return ''
  if hasattr(g,'geoms'):return ''.join(map(forma,g.geoms))
  if g.geom_type=='Polygon':
   if g.area<.015:return ''
   return ''.join('M'+' '.join(map(point,r.coords))+'Z'for r in[g.exterior,*g.interiors])
  if g.geom_type not in ('LineString','LinearRing'):return ''
  return 'M'+' '.join(map(point,g.coords))
 lines=[]
 def draw(g,c,stroke,ancho,op=1,extra=''):
  d=forma(g)
  if d:lines.append(f'<path d="{d}" fill="{c}" fill-rule="evenodd" stroke="{stroke}" stroke-width="{ancho}" opacity="{op}" {extra}/>')
 lines.append('<rect width="640" height="480" fill="#e9e7d6"/>')
 for i,e in lomas(w,rect):
  if i==0:draw(e,'#a8c6cc','#6699a3',1)
  elif i==1.45:
   if k=='U01':draw(e.boundary,'none','#b8a079',1.8,.66)
  elif i>0:draw(e.boundary,'none','#beaf8b',.85,.56)
 pal={'calle':('#d0c7ae','#ae9d80',1),'cerca':('#765e47','#705b46',1),'barca':('#557988','#3f6170',1),'bomba':('#4c8ca0','#396678',1),'hito':('#30585a','#173b3d',1.8),'arbol':('#819978','#677e63',.6),'mata':('#adc091','#83946b',.65),'leña':('#ae9069','#74674e',.7),'carga':('#b08d61','#8c6339',.9)}
 def grupo(s):
  if s['tipo']=='calle':return 1
  if s['tipo']in TIPOS:return 2
  if s['tipo']=='hito':return 4
  return 3
 for q in sorted(v.values(),key=grupo):
  t=q['tipo'];shape=q['vis']
  if t=='agua' or not rect.intersects(shape):continue
  if t in TIPOS:shape=shape.simplify(.35)
  else:shape=shape.simplify(.127 if t!='hito'else .09)
  c,s,u=pal.get(t,('#aca18f','#86715a',.91))
  draw(shape.intersection(rect),c,s,u,.6 if t in TIPOS else 1)
 if k=='U02':draw(patio().intersection(rect),'#d0a654','#927238',1.4,.74)
 for tipo,(rad,line) in rutas(k).items():
  t=line.intersection(rect)
  draw(t,'none','#faf5db',3.3,.96)
  draw(t,'none','#995331',1.65,1,'stroke-dasharray="4.3 4.8"')
 for n,pts in bordes(k,v[k]['m']).items():
  if n in EJES[k]:draw(sh.LineString(pts[[0,-1]]),'none','#f18c50',3.6)
 for i in range(0,641,80):lines.append(f'<path d="M{i} 0v480" stroke="#525d50" opacity=".10"/>')
 for i in range(0,481,80):lines.append(f'<path d="M0 {i}h640" stroke="#525d50" opacity=".10"/>')
 lines.append(f'<g fill="#173c36" font-family="Arial,sans-serif" font-weight="bold" font-size="15"><rect x="14" y="12" width="38" height="55" rx="8" fill="#fffdf3" opacity=".95"/><path d="M33 18l9 23-9-5-9 5z"/><text x="33" y="58" text-anchor="middle">N</text><rect x="14" y="427" width="108" height="39" rx="7" fill="#fffdf3" opacity=".95"/><path d="M28 445v6h{sc*10:.1f}v-6" fill="none" stroke="#173c36" stroke-width="2.8"/><text x="28" y="444">10 m</text></g>')
 return dict(cx=cx,cz=cz,sc=sc,paths=''.join(lines))
def preparar(root,sec):
 prev=solares();m=read(root/'Baltic-Hitos.json')
 assert m['mapa']==read(root/'Baltic-Tres-Hitos.json')['mapa']
 w=cargar(sec);items=read(sec/'seleccion.json')['cambios']
 assert m['mundo']==code(w.buf)
 data={k:plano_local(k,w,items) for k in IDS}
 for key,pre in prev.items():
  u=data[pre['zona']];x,_,z=pre['pies']
  assert abs(x-u['cx'])*u['sc']<305 and abs(z-u['cz'])*u['sc']<228
 save(root/'cartografia.json',data)
 print('Plantas',' / '.join(k+' '+str(len(q['paths']))for k,q in data.items()))
if __name__=='__main__':preparar(*(Z/d for d in sys.argv[1:]))
