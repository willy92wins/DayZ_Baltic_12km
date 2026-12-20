"""Lectura de huellas nativas. Las posiciones del WRP ya incluyen la compensación del centro."""
from arrabal import *
from catalogo import vertices,caras,nearlod
BARRIO=sh.box(-71,-62,43,33)
RECINTO=sh.box(-39,-42,25,20)
def estampa(p):
 name=Path(p).stem
 if '/rail/'in p:return 'vias'
 if '/locales/'in p:return 'calle'
 if name.startswith('sidewalk'):return 'acera'
 if name.startswith('lamp'):return 'farola'
 if name.startswith('t_'):return 'arbol'
 if name.startswith('b_'):return 'mata'
 if name.startswith('wall_'):return 'tapia'
 if name.startswith(('house','city_','garage','rail_')):return 'casa'
 if p==MODEL:return 'estacion'
 return 'mueble'
def vs(l,m):return local(vertices(l,np.zeros(3))@m[:9].astype(float).reshape(3,3)+m[9:])
def cubierta(q):
 if len(q)<3:return sh.Polygon()
 return sh.MultiPoint(q[:,:2]).convex_hull.simplify(.009)
def silueta(l,m,lim=.16):
 if not l:return sh.Polygon()
 q=vs(l,m)
 tri=np.array(list(caras(l)),int)
 if len(tri)==0:return sh.Polygon()
 pts=q[tri]
 if lim is not None:pts=pts[(pts[:,:,2].max(axis=1)>-1.6)&(pts[:,:,2].min(axis=1)<lim)]
 if not len(pts):return sh.Polygon()
 fs=sh.polygons(pts[:,:,:2]);a=sh.area(fs)
 return sh.union_all(fs[a>1e-8],grid_size=.0005).simplify(.001)
def modelo(n,ta=None,f=None):
 if n.startswith('dz/'):bs=(Path('P:/')/n).read_bytes()
 else:
  assert n.startswith(WORLD+'/')
  a=n[len(WORLD)+1:]
  if ta is None:
   _,ta,_=table(PRIV/PBO)
   with (PRIV/PBO).open('rb') as g:bs=get(g,ta[a])
  else:bs=get(f,ta[a])
 m=od.ODOL.from_bytes(bs,strict=True)
 assert not m.lod_errors
 return m,code(bs)
def resumen(m,U,k):
 g,r=nearlod(m,1e13),nearlod(m,3e15)
 v=m.lods[0]
 if k in ('arbol','mata'):v=next((l for l in m.lods if l.resolution<3.5 and len(l.vertices)>80),v)
 q=vs(v,U);ax=vs(g,U) if g else np.empty((0,3))
 geo=cubierta(ax)
 vis=cubierta(q)
 if k in ('arbol','mata'):
  bases=ax[ax[:,2]<=2.6]
  if len(bases)>2:geo=cubierta(bases)
  if geo.is_empty or geo.area==0:geo=sh.Point(local(U[9:])[:2]).buffer(.18 if k=='arbol'else .32)
 elif k=='farola':
  geo=cubierta(q[q[:,2]<2])
 elif k=='estacion':
  geo=sh.box(-18.5,-6.5,18.5,6.5)
 elif k in ('acera','vias','calle'):
  g0=silueta(v,U,None)
  if not g0.is_empty:vis=g0
 if geo.area<.0001 and k not in ('vias','calle','acera'):geo=vis
 pis=silueta(r,U,None) if k in ('vias','estacion','calle','acera','casa') and r else sh.Polygon()
 return dict(tipo=k,vis=vis.wkt,geo=geo.wkt,piso=pis.wkt,ext=[q.min(0),q.max(0)])
def recoger():
 q=vecinos()
 groups=defaultdict(list)
 for i,a in q.items():
  if not sh.contains(BARRIO.buffer(25 if a['path'].startswith(WORLD) else 12),sh.Point(a['p'][:2])):continue
  groups[a['path']].append((i,a))
 _,ta,_=table(PRIV/PBO);resp={}
 with (PRIV/PBO).open('rb') as f:
  for n,s in sorted(groups.items()):
   k=estampa(n);m,h=modelo(n,ta,f)
   for i,e in s:
    data=resumen(m,e['m'],k)
    lo,hi=data['ext']
    if lo[0]>43 or hi[0]<-71 or lo[1]>33 or hi[1]<-62:continue
    resp[i]={**e,**data,'sha':h}
    if k in ('acera','estacion','vias','calle') and -53<e['p'][0]<22:print(i,Path(n).stem,k,np.round([lo,hi],2).ravel(),flush=True)
   del m
 save(DAT/'volumen.json',resp)
 print('Huellas',len(resp),flush=True)
def inventario():
 d=read(DAT/'volumen.json');r={}
 for i,a in d.items():
  for k in ('vis','geo','piso'):a[k]=sh.from_wkt(a[k])
  for k in ('m','p','ext'):a[k]=np.asarray(a[k])
  r[int(i)]=a
 return r
def esquema(path,zoom=(-56,-46,36,26),u=17,extra=None):
 x0,y0,x1,y1=zoom
 mm=int((x1-x0)*u);nn=int((y1-y0)*u)
 im=Image.new('RGB',(mm,nn),'#eee6cd')
 dr=ImageDraw.Draw(im)
 def pt(p):return (round((p[0]-x0)*u),round((y1-p[1])*u))
 def poly(geom,fill,edge=None,peso=1):
  if geom.is_empty:return
  if geom.geom_type=='Polygon':
   pp=[pt(a)for a in geom.exterior.coords]
   dr.polygon(pp,fill,outline=edge,width=peso)
   for h in geom.interiors:dr.polygon([pt(a)for a in h.coords],'#eee6cd',outline=edge)
  elif geom.geom_type=='LineString':dr.line([pt(a)for a in geom.coords],edge or fill,peso,joint='curve')
  elif hasattr(geom,'geoms'):
   for g in geom.geoms:poly(g,fill,edge,peso)
 fuentes='C:/Windows/Fonts/'
 fn=ImageFont.truetype(fuentes+'consola.ttf',13);f2=ImageFont.truetype(fuentes+'consolab.ttf',14)
 def tag(a,t,c='#15191e'):dr.text(pt(a),t,font=fn,anchor='mm',fill=c,stroke_width=1,stroke_fill='#fafae9')
 d=inventario()
 for i,a in sorted(d.items(),key=lambda z:z[1]['tipo']):
  k=a['tipo']
  if k in ('arbol','mata'):continue
  if k in ('vias','estacion','calle','acera'):poly(a['vis'],'#c5bfaa','#8b8b6a')
  if k in ('vias','estacion','calle','acera') and not a['piso'].is_empty:poly(a['piso'],'#aeb4b6' if k=='calle' else '#d3c4b1','#625b50')
  if k in ('calle','vias','acera'):continue
  poly(a['geo'],'#a67b61' if k in ('casa','estacion') else '#914933','#552c31')
 for i,a in d.items():
  if a['tipo']in ('arbol','mata'):
   poly(a['vis'],None,'#8ba16b')
   poly(a['geo'],'#526a42','#243e2a')
  if a['tipo']=='farola':poly(a['geo'].buffer(.1),'#131c3a')
 for x in range(x0,x1):
  if x%5==0:dr.line([pt((x,y1)),pt((x,y0))],'#8c9083')
 for y in range(y0,y1):
  if y%5==0:dr.line([pt((x0,y)),pt((x1,y))],'#8c9083')
 if extra:extra(poly,tag,dr,pt,fn)
 else:
  for i,q in d.items():
   x,y=q['p'][:2]
   if q['tipo']in ('arbol','mata','tapia','acera')or not x0+1<x<x1-1:continue
   tag((x,y-.45),Path(q['path']).stem[:14] if q['tipo']not in ('mueble','farola')else str(i)[-4:])
 for x in range(x0,x1):
  if x%5==0:
   for y in [y0+.6,y1-.6]:tag((x,y),str(x))
 for y in range(y0,y1):
  if y%5==0:
   for x in [x0+.68,x1-.68]:tag((x,y),str(y))
 buf=io.BytesIO();im.save(buf,format='PNG');put(path,buf.getvalue())
if __name__=='__main__':
 if not (DAT/'volumen.json').exists():recoger()
 esquema(E/'antes.png')
