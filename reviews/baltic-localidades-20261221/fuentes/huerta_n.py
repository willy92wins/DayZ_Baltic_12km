"""Grava superficial de la huerta de Síverski. Recuperar la pisada sin modificar la primera resolución."""
from cauce_n import *
from ribera_n import terreno_sv
import lecho_n as fondo
import zipfile
MODELO2='baltic_water_v30/p31_a894d1ae33585145.p3d'
ID2=16820980
P0=np.array([7896.,NIVEL,6708.])
PIN2='763546fe8b31d41c28379c0bf86501a4f89a7df11a7913570e970033c3ce87db'
ML2='ed134968fabaaf7ba46a67a9fcd192c29c452365bd9ae54fd7de1aa3de524025'
CAJA2=REV.parent/'baltic-51-20261216/edicion/Riberas51-V.zip'
PINCAJA2='b61425df7752c80c4dd9a7dffe17c22da07e21b2c6dc5f5b46f34574486c979b'
MARCO=(7824.,6684.,7870.,6713.)
def leer(buf):
 o=fm.od.ODOL.from_bytes(buf,strict=True)
 assert not o.lod_errors and o.version==56 and len(o.lods)==4
 a,geo,mem,b=o.lods
 face=recuperar(R51,'c706aa6617bd8a4bc9df7f1119fbbc6d56504365275a6fd7fe3f2dad5542ac8b',('face',),np=np,pairwise=itertools.pairwise,xyz=lambda v:np.asarray(fm.xyz(v)))['face']
 mat=np.vstack([np.eye(3),P0])
 capas=[face(z,mat,k)for z,k in [(a,'vista'),(b,'agua'),(a,'gravaV'),(b,'grava')]]
 return o,capas
def actual():
 b=contenido(*capas.fuente(MODELO2))
 assert code(b)==PIN2
 return leer(b)
def sin_cubrir():
 o,(w,y,v,u)=actual()
 ix=cKDTree(u.mean(1)).query(v.mean(1))[0]<.00005
 assert ix.sum()==len(u)==3406
 assert fondo.comparar_grava(u,v[ix])<.00005
 red=v[~ix]
 assert len(red)==7552 and np.max(np.abs(red[:,:,::2]*5-np.round(red[:,:,::2]*5)))<.00004
 return red
def suelo(h):
 x,z=np.meshgrid(np.arange(7818.,7879.,6.),np.arange(6678.,6727.,6.))
 y=h[2047-(z/6).astype(int),(x/6).astype(int)]
 xyz=np.stack([x,y,z],-1)
 t=np.stack([xyz[:-1,:-1],xyz[:-1,1:],xyz[1:,:-1],xyz[1:,1:]],2).reshape(-1,4,3)
 r=t[:,[[0,1,2],[2,1,3]]].reshape(-1,3,3)
 assert np.max(abs(cota(h,r[:,:,::2].mean(1))-r[:,:,1].mean(1)))<1.e-6
 return r
def alturas(t,xz):
 cr=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 assert abs(cr[:,1]).min()>1.e-10
 return t[:,0,1]-((xz-t[:,0,::2])*cr[:,::2]).sum(-1)/cr[:,1]
def piezas_base(h,marco=MARCO):
 # Las piezas próximas a la huerta se mantienen en el paquete final. El recodo queda fuera.
 a=suelo(h);x,z,v,u=marco
 from paquete_n import cargar_w
 m=cargar_w('zona02')
 assert code(m.buf)==E0
 ext=[]
 for uid in (16820890,ID2,16820981):
  v0,=m.obj[m.obj['ids']==uid]
  nom=m.n[v0['model']]
  pose0=v0['matrix'].reshape(4,3).astype(float)
  assert nom.startswith('baltic_water_v30/')and np.array_equal(pose0[:3],np.eye(3))
  if uid==ID2:assert nom==MODELO2 and np.array_equal(pose0[3],P0)and np.sum(m.obj['model']==v0['model'])==1
  _,lev=leer(contenido(*capas.fuente(nom)))
  ext.append(lev[-1]-P0+pose0[3])
 b=np.concatenate(ext).astype('f').astype(float)
 b=b[((b[:,:,::2].min(1)<[v,u])&(b[:,:,::2].max(1)>[x,z])).all(1)]
 return np.concatenate([a,b])
def por_encima(t,b,eps=.002):
 # Una cara puede sobresalir donde se cortan dos soportes, aun cuando sus esquinas estén tapadas.
 # Solo se descarta cuando un soporte la cubre por entero o su unión la tapa en todos los vértices.
 pol=sh.polygons(t[:,:,::2]);prev=sh.polygons(b[:,:,::2])
 i,j=sh.STRtree(prev).query(pol,predicate='intersects')
 inter=sh.intersection(pol[i],prev[j])
 m=sh.area(inter)>1.e-12;i=i[m];j=j[m];inter=inter[m]
 x,k=sh.get_coordinates(inter,return_index=True)
 delta=alturas(t[i[k]],x)-alturas(b[j[k]],x)
 top=np.full(len(inter),-1.e3);np.maximum.at(top,k,delta)
 seg=np.full(len(t),-1.e3);np.maximum.at(seg,i,top)
 assert seg.min()>-900
 tapadas=(top<-eps)
 oculto=np.zeros(len(t))
 oculto[i[tapadas&(sh.area(inter)>sh.area(pol[i])-1.e-10)]]=1
 completar=(oculto==0)&(seg>=-eps)
 investigar=np.unique(i[completar[i]&tapadas])
 casos=collections.defaultdict(list)
 for it in np.flatnonzero(completar[i]&tapadas):casos[i[it]].append(inter[it])
 for ii in investigar:
  if sh.difference(pol[ii],sh.union_all(casos[ii])).area<1.e-10:oculto[ii]=1
 return (oculto==0)&(seg>=-eps)
def celdas(t):
 pt=np.rint(t[:,:,::2]*5).astype(int);idx=pt.min(1)
 assert np.all(pt.max(1)-idx==1)
 c=collections.defaultdict(list)
 for i,k in enumerate(idx):c[tuple(k)].append(i)
 assert max(map(len,c.values()))<=2
 return c
def agrupar(t,err=.0018):
 c=celdas(t)
 a=[k for k in c if len(c[k])==2]
 hechos=set()
 zonas=[]
 for sx,sz in ((3,2),(2,3),(2,2),(2,1),(1,2),(1,1)):
  for k in a:
   if k in hechos:continue
   x,z=k
   ks=[(x+i,z+j)for i in range(sx) for j in range(sz)]
   if any(l in hechos or len(c.get(l,()))!=2 for l in ks):continue
   ids=sum((c[l]for l in ks),[])
   v=t[ids].reshape(-1,3)
   q,ind,cnt=np.unique(v[:,::2],axis=0,return_index=True,return_counts=True)
   h=v[ind,1];p=q-q.mean(0)
   assert len(q)==(sx+1)*(sz+1)
   f=np.linalg.lstsq(np.c_[p,np.ones(len(p))],h,rcond=None)[0]
   alt=np.c_[p,np.ones(len(p))]@f
   dif=alt-h
   if np.ptp(dif)<err:
    cap=v[ind].copy();cap[:,1]=alt-dif.max()-.000015
    a1=[0,(sz+1)*sx,len(q)-1,sz]
    zonas.append((cap[a1],ids,np.ptp(dif)))
   elif sx==sz==1:
    m=t[ids]
    p1=v[ind].copy()[[0,2,3,1]]
    # En el par original se mantiene la diagonal convexa. Para el pliegue entrante se invierte
    # y se baja el techo la diferencia exacta entre ambas diagonales en su cruce.
    mid=h[cnt==2].mean();otra=h[cnt==1].mean()
    if otra-mid>err:continue
    usar=(cnt[0]==2)^(otra>mid)
    p1[:,1]-=max(otra-mid,0)+.000015
    if not usar:p1=np.roll(p1,1,axis=0)
    zonas.append((p1,ids,max(otra-mid,0)))
   else:continue
   hechos.update(ks)
 for k in c:
  if k not in hechos:zonas.extend([(t[i],[i],0.)for i in c[k]])
 assert sorted(k for p,g,e in zonas for k in g)==list(range(len(t)))
 return zonas
def armar(py,lod,top,i):
 # Un poliedro convexo por apoyo. La cara superior se coloca dentro de la grava visible.
 n=len(top);assert n in (3,4)
 bot=top.copy();bot[:,1]=top[:,1].min()-.125
 q=np.vstack((top,bot))
 inicio=len(lod.points);sel=py.Selection(lod.points,lod.faces)
 for v in q:
  a=py.Point();a.coords=tuple(v);a.mass=1
  lod.points.append(a);sel.points[a]=1
 caras=[]
 for j in range(1,n-1):caras.extend([[0,j,j+1],[n,n+j,n+j+1]])
 for j in range(n):
  k=(j+1)%n;caras.append([j,k,n+k,n+j])
 vol=0.
 for ids in caras:
  v=q[ids];a=np.cross(v[1]-v[0],v[2]-v[0])
  if a@(v[0]-q.mean(0))>0:ids=ids[::-1];v=q[ids];a=-a
  a/=np.linalg.norm(a)
  assert ((q-v[0])@a).min()>-.000008
  lod.facenormals.append(tuple(a))
  f=py.Face(lod.points,lod.facenormals)
  for j in ids:
   t=py.Vertex(lod.points,lod.facenormals)
   t.point_index=inicio+j;t.normal_index=len(lod.facenormals)-1;t.uv=(0.,0.)
   f.vertices.append(t)
  lod.faces.append(f);sel.faces[f]=1
  if len(v)==4:assert abs((v[3]-v[0])@a)<1.e-7
  vol+=sum(np.linalg.det(v[[0,j,j+1]]-q.mean(0))/6 for j in range(1,len(v)-1))
 assert vol<-.001
 lod.selections[f'Component{i:04d}']=sel
def ajuste(vertical,red):
 vl=sh.polygons(vertical[:,:,::2]);sol=sh.polygons(red[:,:,::2])
 i,j=sh.STRtree(vl).query(sol,predicate='intersects')
 seccion=sh.intersection(vl[j],sol[i])
 pts,k=sh.get_coordinates(seccion,return_index=True)
 dif=alturas(vertical[j[k]],pts)-alturas(red[i[k]],pts)
 area=sh.union_all(vl)
 assert abs(sum(sh.area(vl))-area.area)<.00001
 assert area.symmetric_difference(sh.union_all(sol)).area<.00002
 assert abs(sum(sh.area(sol))-area.area)<.00002
 return float(dif.min()),float(dif.max())
@lru_cache(maxsize=1)
def tallar():
 a=piezas_base(terreno_sv()[0])
 assert len(a)==7297 and code(a.tobytes())=='8da575579aa1b53fc50dae5bd9d59e7f05957b057ee0971185fe8a2bdffa7d28'
 c=sin_cubrir();v=c[por_encima(c,a,.0025)]
 assert len(v)==1365 and code(v.tobytes())=='062a93f015fdf5c9db2d3946b6683b8cf1db2e2993afe53ee55401e75068c6d7'
 g=agrupar(v,.00238)
 assert len(g)==563
 m=np.concatenate([p[None] if len(p)==3 else p[[[0,1,2],[0,2,3]]]for p,_,_ in g])
 lo,hi=ajuste(m,v)
 print('Apoyos de la huerta',len(g),len(m),len(v),lo,hi,flush=True)
 assert lo>-.00241 and hi<.000001
 return v,m,g
def normales(g):
 # Una sola normal por punto en Geometry. Se conservan las caras, sus órdenes y la pertenencia a cada componente.
 assert all(not(f.material or f.texture)for f in g.faces)
 nd=np.array(g.facenormals)
 cnt=np.zeros((len(g.points),3))
 for fa in g.faces:
  for v in fa.vertices:cnt[v.point_index]+=nd[v.normal_index]
 y=np.linalg.norm(cnt,axis=1)
 assert y.min()>.1
 g.facenormals[:]=list(map(tuple,cnt/y[:,None]))
 for fa in g.faces:
  for v in fa.vertices:v.normal_index=v.point_index
def fuente(py,root):
 assert sha(CAJA2)==PINCAJA2
 with zipfile.ZipFile(CAJA2)as z:
  assert code(z.read('odol/'+MODELO2))==PIN2
  b=z.read('mlod/'+MODELO2)
 assert code(b)==ML2
 m=py.P3D(io.BytesIO(b));del b
 vis,geo,mem,rd=m.lods
 assert len(vis.faces)==20082 and len(geo.selections)==3406 and len(rd.faces)==3799
 añadir=recuperar(R51.with_name('trias.py'),fondo.TALLER,('add_mesh',),np=np,py3d=py)['add_mesh']
 v,_,g=tallar()
 p,via=np.unique((v-P0).reshape(-1,3),axis=0,return_inverse=True)
 añadir(rd,p,via.reshape(-1,3),texture=fondo.SUELO,upward_normal=True,uv=p[:,::2]/[3.63,-3.63])
 for i,(pol,ids,d)in enumerate(g):armar(py,geo,pol-P0,i+3407)
 assert len(geo.selections)==3969 and len(rd.faces)==5164
 assert len(geo.points)==24634 and len(geo.facenormals)==len(geo.faces)==31293
 normales(geo)
 assert len(geo.facenormals)==len(geo.points)<30000
 buf=io.BytesIO();m.write(buf)
 return outdata(root/'project'/MODELO2,buf.getvalue())
def poblacion(a):
 p=np.array([fm.xyz(v) for v in a.vertices])
 tr=[]
 for face in a.faces:
  ix=face.vertex_indices
  assert len(ix)in (3,4)
  if len(ix)==4:
   t=p[list(ix)]
   n=np.cross(t[1]-t[0],t[2]-t[0])
   assert abs(n[1])<.0000001 and abs((t[3]-t[0])@n)<.000001
  for j in range(1,len(ix)-1):tr.append([ix[0],ix[j],ix[j+1]])
 return p[np.array(tr,int)]
def cotejar_total(a,b):
 def registros(t):
  return collections.Counter(tuple(sorted(tuple(x)for x in tr))for tr in t)
 r=registros(a);q=registros(b)
 assert not (r-q)
 return q-r
def apariencia(lod):
 # odol_reader.py:229 y 296. El orden de secciones puede cambiar al incluir el material.
 posiciones=[tuple(fm.xyz(q))for q in lod.vertices]
 capas=[np.asarray(z.uv_data).reshape(-1,2)for z in lod.uv_sets]
 assert all(len(q)==len(posiciones)for q in capas)
 atributos=[(p,*(tuple(z[i])for z in capas))for i,p in enumerate(posiciones)]
 firmas=collections.Counter()
 for s in lod.sections:
  assert s.short_indices and 0<=s.material_index<len(lod.materials) and 0<=s.texture_index<len(lod.textures)
  v=lod.materials[s.material_index]
  k=(lod.textures[s.texture_index],v.material_name,s.special,v.vertex_shader,v.pixel_shader,tuple(t.texture for t in v.stage_textures))
  for j in s.get_face_indices(lod.faces):
   a=tuple(atributos[i]for i in lod.faces[j].vertex_indices)
   assert len(a)==3
   firmas[k,min(a,a[1:]+a[:1],a[2:]+a[:2])]+=1
 assert sum(firmas.values())==len(lod.faces)==20082
 return firmas
def verificar(raw):
 viejo,(va,co,gr,pi)=actual()
 nuevo,(vb,ca,gv,ps)=leer(raw)
 v,m,g=tallar()
 assert len(nuevo.lods[1].named_selections)==3969
 assert np.array_equal(fm.xyz(nuevo.model_info.bounding_center),np.zeros(3))
 assert len(va)==len(vb)==len(co)==len(ca)==393
 e=[]
 for a,b in zip(viejo.lods,nuevo.lods):
  assert (a.resolution,a.named_properties,set(a.textures))==(b.resolution,b.named_properties,set(b.textures))
  assert sorted(k.material_name for k in a.materials)==sorted(k.material_name for k in b.materials)
  if a is viejo.lods[0]:assert apariencia(a)==apariencia(b)
  if b.faces:
   diff=cotejar_total(poblacion(a),poblacion(b))
   e.append(sum(diff.values()))
  else:assert [fm.xyz(x)for x in a.vertices]==[fm.xyz(x)for x in b.vertices]
 assert not cotejar_total(gr,gv)
 assert not cotejar_total(va,vb) and not cotejar_total(co,ca)
 assert not cotejar_total(np.concatenate([pi,v]),ps)
 assert e==[0,sum(8 if len(p)==3 else 12 for p,_,_ in g),len(v)]
 tri=poblacion(nuevo.lods[1])+P0
 antes=poblacion(viejo.lods[1])+P0
 def arriba(t):
  return t[np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,1]>.0001]
 assert len(arriba(tri))==len(m)+len(arriba(antes))
 delta=cotejar_total(arriba(antes),arriba(tri))
 techos=np.array(list(delta.elements()))
 err=fondo.comparar_grava(techos,m)
 lo,hi=ajuste(techos,v)
 assert lo>-.00242 and hi<.00001
 print('Caras originales conservadas',e,'margen',lo,hi,flush=True)
 return dict(modelo=MODELO2,oid=ID2,anterior=PIN2,mlod_anterior=ML2,fuente_anterior=PINCAJA2,compiled=code(raw),
  original=[len(l.faces)for l in viejo.lods],final=[len(l.faces)for l in nuevo.lods],apoyos=len(g),contactos=len(v),
  error=err,separacion=[lo,hi],cambio_visible=0,puesto=P0.tolist())
