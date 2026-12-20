"""Capa de rodadura visual. Geometría propia y materiales nativos. Sin Geometry ni Roadway duplicados."""
from recurso import *
from pasos import *
CARPETA='firmes01'
CURSOS=[
 ('M-oeste',True,True),('M-paseo',True,True),('M-mercado',True,False),('M-estación',False,False),('M-plaza',False,True),
 ('B-camino',True,True),('B-era',False,True),
 ('U-playa',True,True),('U-bar',False,True),('U-colina',False,True),
 ('P-carga',True,True),('P-giro',False,True)]
def alineacion(p):
 v=matriz(p)
 curvas=[v[0]]
 for a,b,c in zip(v,v[1:],v[2:]):
  t=min(norm(b-a)*.39,norm(c-b)*.39,8.)
  if t<.24:curvas.append(b);continue
  # Tangentes compartidas entre subtramos. La curva solo sustituye metros próximos al vértice.
  r=b-t*un(b-a);s=b+t*un(c-b)
  u=np.linspace(0,1,1+max(4,int(t*1.1)))[:,None]
  curvas.extend(r*(1-u)**2+2*u*(1-u)*b+s*u**2)
 curvas.append(v[-1])
 return sh.LineString(curvas)
def recursos(t,extremo):
 tex,mat=material(t)
 if extremo:tex=VIA+'\\'+('asf3_kr_ca.paa'if t=='firme'else'grav_dirt_konec_ca.paa')
 for n in (tex,mat):assert (PROJ/n).is_file()
 return tex,mat
def piezas():
 calle={p.nom:p for p in calles()}
 limpio=sh.GeometryCollection()
 for num,(name,ori,fin) in enumerate(CURSOS):
  ruta=calle[name]
  # El remate del giro no se dobla sobre sí mismo. La última aproximación a la nave es grava de patio.
  line=alineacion(ruta.xy if name!='P-giro'else [*ruta.xy[:2],(3188.4,8754.8),(3194.,8754.6),(3197.9,8757.)])
  # Los extremos se disuelven en el firme de tierra. No se toca el asfalto real en los tres empalmes.
  long=line.length
  tipo='firme'if ruta.firme=='calzada'else 'tierra'
  radio=ruta.ancho*.5+(.57 if tipo=='firme'else .36)
  if name=='M-oeste':radio=3.51
  # 1.33 m por sección como máximo. Marcar los seis metros extremos con la textura nativa de terminación.
  ini=6.25 if ori else 0.;end=long-6.25 if fin else long
  nodes=np.linspace(ini,end,int(np.ceil((end-ini)/1.31))+1)
  if ori:nodes=np.r_[np.linspace(0,ini,6)[:-1],nodes]
  if fin:nodes=np.r_[nodes,np.linspace(end,long,6)[1:]]
  at=lambda d:sh.get_coordinates(sh.line_interpolate_point(line,np.clip(d,0.,long)))
  center=at(nodes);vec=at(nodes+.90)-at(nodes-.90);vec/=norm(vec)[:,None]
  n=vec[:,::-1]*[1,-1]
  assert np.max(norm(np.diff(n,axis=0)))<.7,name
  borde=np.stack([center-radio*n,center+radio*n],1)
  nids=np.unique(np.linspace(0,len(nodes)-1,1+math.ceil(long/42.)).round().astype(int))
  cubierto=[]
  for seg,(a,b)in enumerate(pairwise(nids)):
   origin=np.round(center[(a+b)//2])
   model,hi,geo=nueva()
   for i in range(a,b):
    first=ori and nodes[i+1]<=ini+1e-4;last=fin and nodes[i]>=end-1e-4
    tex,mat=recursos(tipo,first or last)
    quad=borde[[i,i,i+1,i+1],[0,1,1,0]]
    ar=sh.Polygon(quad)
    assert ar.is_valid,(name,i,ar)
    trim=ar.difference(limpio)
    if trim.is_empty:continue
    datos=[]
    for pedazo in sh.get_parts(trim):
     if pedazo.area<.0005:continue
     for tri in sh.get_parts(sh.constrained_delaunay_triangles(pedazo)):
      if tri.area<.00035:continue
      ps=sh.get_coordinates(tri)[:3]
      # Posición longitudinal por interpolación de ambas aristas, para que la fase UV no se corte en una curva.
      param0=ps-center[i]
      e0=center[i+1]-center[i]
      delta=np.clip((param0@e0)/(e0@e0),0.,1.)
      for _ in range(3):
       vv=n[i]+delta[:,None]*(n[i+1]-n[i]);ctr=center[i]+delta[:,None]*e0
       lat=(vv*(ps-ctr)).sum(1)/(vv*vv).sum(1)
       delta=np.clip(((param0-lat[:,None]*vv)@e0)/(e0@e0),0.,1.)
      s=nodes[i]+delta*(nodes[i+1]-nodes[i])
      u=np.clip(.5+lat/(2*radio),0.,1.)
      v=s/6.25 if first else (long-s)/6.25 if last else (end-s)*3/25.
      xyz0=np.column_stack([ps[:,0]-origin[0],np.zeros(3),ps[:,1]-origin[1]])
      block(hi,xyz0,[(0,1,2)],tex,np.stack([u,v],1),orient=UP)
      hi.faces[-1].material=mat
    cubierto.append(trim)
   if not hi.faces:continue
   for p in hi.points:p.flags=1
   nam='f%02d_%02d'%(num+1,seg+1)
   yield dict(n=nam,tramo=name,modelo=model,caras=len(hi.faces),org=origin,t=tipo,longitud=long)
  # En los encuentros la franja secundaria se recorta contra el borde interior del pliegue de grava.
  limpio=sh.union_all([limpio,line.buffer(radio*.90,cap_style='flat',quad_segs=12)])
def autor(root):
 path=preparar(root)
 rows=[]
 for q in piezas():
  b=io.BytesIO();q.pop('modelo').write(b)
  p=put(path/(q['n']+'.p3d'),b.getvalue())
  rows.append(dict(q,fuente=code(b.getvalue())))
 save(root/'obra.json',rows)
 return rows
def cargar(root,h):
 rows=read(root/'obra.json');acta=read(root/'resultado.json')
 result=[]
 for q in rows:
  path=root/'native/output'/(q['n']+'.p3d')
  b=path.read_bytes()
  assert acta['salida'][path.name]==code(b)
  model=od.ODOL.from_bytes(b,strict=True)
  c=matriz(xyz(model.model_info.bounding_center))
  l=model.lods[0]
  assert len(model.lods)==2 and len(model.lods[1].faces)==0 and len(l.faces)==q['caras']
  assert all(t==319 for t in l.clip) and all(t.special==(0x2c112 if l.textures[t.texture_index]==recursos(q['t'],True)[0] else 0x24112) for t in l.sections)
  assert all(t.startswith(VIA+'\\')for t in l.textures)
  x,z=q['org'];p=matriz([x,coords(h,q['org']),z])
  mat=np.r_[np.eye(3).ravel(),p+c]
  result.append(dict(nombre=path.name,ref='via-'+q['n'],uso='rodadura',loc=q['tramo'][0],path=WORLD+'/locales/'+path.name,sha=code(b),matrix=mat.astype('f')))
 return result
def trabajo():
 root=TALLER/CARPETA
 rows=autor(root)
 print(len(rows),'modelos,',sum(q['caras']for q in rows),'triángulos',flush=True)
 out=compilar(root)
 locs=cargar(root,firme()[0])
 save(root/'locales.json',locs)
 print('lectura completa',len(locs))
if __name__=='__main__':trabajo()
