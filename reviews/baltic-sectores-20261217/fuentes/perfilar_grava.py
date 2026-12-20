from descubrir_via import *
from cerrar_testero import laterales
# Sólo actúa en la primera resolución visual, donde el P3D de carretera contiene las dos bandas de grava.
def resolver(grupo):
 out=defaultdict(list)
 for q in grupo:
  if q['tipo']=='boca-jct':
   # El borde del abanico termina ya 68-88 cm dentro del arcén que continúa. La cara opuesta se clausura en la pieza que sobresale.
   otro=grupo[q['otros']]
   p,a,z=np.array(q['p']);direct=unit((a-p)[::2])
   assert otro['tipo']=='boca-cal'and np.array(otro['fuera'])@direct<-.938
  else:out[q['nombre']].append(q)
 assert len(out)==189 and sum(map(len,out.values()))==384
 return out
sitios=resolver(read(D/'extremos_actuales.json'))
def unt(a):
 return a/np.linalg.norm(a,axis=-1,keepdims=True)
def afinar(l,n):
 fs=[f for f in l.faces if f.texture==ff.GRAVEL]
 if not fs:return dict(caras=0)
 loc=reg[n]['origin']
 # Parejas de vértices realmente superpuestos en planta, una cara horizontal de árido y otra a 1:2.
 p=np.array([vertex(l,f)for f in fs]);assert p.shape==(len(fs),3,3)
 nv=np.asarray([l.facenormals[f.vertices[0].normal_index]for f in fs])
 assert (nv[:,1]<0).all()
 m0=nv[:,1]>-.993
 if not m0.any():return dict(caras=0)
 ids=np.stack([m0]*3,1).ravel()
 # Dos niveles geométricos pueden ocupar el mismo XZ. El plano continuo 21 mm bajo el asfalto no se expone.
 keys=np.ascontiguousarray(p[:,:,::2].reshape(-1,2)).view('V16').ravel()
 _,i=np.unique(keys,return_inverse=True)
 i=i.ravel()
 nt=i.max()+1;y=p[:,:,1].ravel()
 peak=np.full(nt,-np.inf);np.maximum.at(peak,i[ids],y[ids])
 alto=(abs(y-peak[i])<.0085)
 # Sólo cambia el ala que coincide con el borde de la grava o forma parte de su caída. 
 incluir=np.any(alto.reshape(-1,3),axis=1)
 mask=np.repeat(incluir,3);indices=np.flatnonzero(mask)
 ny=np.repeat(nv,3,axis=0)
 pendiente=np.zeros((nt,3));plano=pendiente.copy()
 np.add.at(pendiente,i[ids],ny[ids])
 np.add.at(plano,i[~ids&alto],ny[~ids&alto])
 wp=np.linalg.norm(pendiente,axis=1)>.0001
 w0=np.linalg.norm(plano,axis=1)>.0001
 pendiente[wp]=unt(pendiente[wp]);plano[w0]=unt(plano[w0])
 shared=wp&w0
 kr=np.zeros(nt,bool)
 if n.startswith('jct_'):
  # En una plaza sin banda horizontal visible se toma la rasante constante.
  up=np.array([0.,-1.,0.])
  kr[i[(np.array([a.uv[0]for f in fs for a in f.vertices])<.0005)&ids]]=True
  plano[kr]=up;shared|=kr
 # Conservar la pendiente física. Suavizar la iluminación desde la corona por un único campo de normales.
 col=pendiente.copy();col[shared]=unt(.23*pendiente[shared]+.77*plano[shared])
 change=alto&wp[i]
 normals=ny.copy();normals[change]=col[i[change]]
 # En los vértices reentrantes de los cruces se conserva parte de la normal específica de cada cara.
 limite=(np.sum(ny*normals,1)<.875)&change
 if np.any(limite):
  normals[limite]=unt(.75*ny[limite]+.25*normals[limite])
 assert np.min(np.sum(ny[indices]*normals[indices],1))>.85,n
 # En las dos fajas, coordenadas de la misma proyección horizontal a un ciclo por dos metros. La fase entre P3D es entera.
 coord=p[:,:,::2].reshape(-1,2)
 tex=(coord+np.remainder(np.asarray(loc)[::2],2.))*.5
 newn={};aj=0
 for j in indices:
  f=fs[j//3];v=f.vertices[j%3]
  v.uv=tuple(tex[j])
  if change[j]:
   ind=i[j]if not limite[j]else -j-1
   if ind not in newn:
    newn[ind]=len(l.facenormals);l.facenormals.append(tuple(normals[j]))
   v.normal_index=newn[ind];aj+=1
 return dict(caras=int(incluir.sum()),ncomp=int(shared.sum()),normales=aj,vertices=len(newn))
def rematar(l,n):
 origin=np.asarray(reg[n]['origin']);triang=[];a0=[]
 original=len(l.faces)
 for q in sitios[n]:
  high,ankle,bt=np.asarray(q['p'])-origin;inclin=high-ankle
  sig=q['orientacion'];dir0=np.array([q['fuera'][0],0.,q['fuera'][1]])
  a=unit((ankle-high)*ff.VEC)
  assert abs(a@dir0)<.00001
  # El doble paso utiliza dos franjas en vez de una.
  lado=[high,ankle,bt]
  if n in antes['no_original']:
   refs=[np.array(p.coords)for p in l.points if np.linalg.norm(np.array(p.coords)-(high+ankle)/2)<.09]
   assert len(refs)>0 and np.ptp(refs,axis=0).max()<.0001,n
   lado.insert(1,refs[0])
  bastion=False
  if q['tipo']=='borde':
   v=atlas['roads'][int(n.split('_')[1])]['p']
   mid=(high+origin-q['ancho']*a)[::2]
   dp=min(leng(mid-v[0]),leng(mid-v[-1]))
   assert dp<.062 or dp>60.
   bastion=dp>60.
  # La aleta cierra el canto triangular. El puente tiene un apoyo de hormigón 10 cm más estrecho en cada lado.
  pts=np.array(lado);f0=len(pts)-1
  tr=[(j,j+1,f0)for j in range(f0-1)]
  if q['tipo']=='boca-cal':ancho=q['ancho']
  elif bastion:ancho=.100
  else:ancho=0
  if ancho>0:
   d=high-ancho*a;d[1]-=.004
   # Retraer el borde interior unos milímetros para que no compita con una cara de apoyo.
   pts=np.vstack([pts,d,bt-ancho*a-dir0*.012])
   tr.extend([(0,f0,f0+1),(f0,f0+2,f0+1)])
  uv=np.stack([.21+(pts-high)@a*.50,.42+(high[1]-pts[:,1])*.50],1)
  prev=len(l.faces)
  ff.block(l,pts,tr,ff.GRAVEL,uv,orient=dir0)
  for f in l.faces[prev:]:
   tri=vertex(l,f)
   assert np.cross(tri[1]-tri[0],tri[2]-tri[0])@dir0<-.018,(n,tri)
   triang.append(tri)
  a0.append(lado)
 return np.asarray(triang).reshape(-1,3,3),a0
def fabricar(n):
 origin=np.asarray(reg[n]['origin']);old=actuante(n);f=ff.py.P3D(io.BytesIO(old))
 assert len(f.lods)==4
 res=afinar(f.lods[0],n);tri,alas=rematar(f.lods[0],n)
 if not len(tri)and not res['caras']:return None,None
 buf=io.BytesIO();f.write(buf);b=buf.getvalue()
 return b,dict(ruta=world+'/via/'+n,anterior=antes['modelos'][n]['actual'],fuente_mlod=code(old),mlod=code(b),acabado=res,caras_nuevas=tri,perfiles=alas,remates=len(alas))
def comprobar(root,n,row):
 antes0=recurso(row['ruta'])
 fd=root/'native/output'/n;dest=fd.read_bytes()
 assert code(antes0)==row['anterior']!=code(dest)
 assert sha(root/'project/rail'/n)==row['mlod']
 a,b=[od.ODOL.from_bytes(k,strict=True)for k in (antes0,dest)]
 assert not a.lod_errors and not b.lod_errors and len(a.lods)==len(b.lods)==4
 dif=abs(xyz(a.model_info.bounding_center)-xyz(b.model_info.bounding_center))
 assert dif.max()<.000003,(n,dif)
 nuevas=Counter(tuple(sorted(tuple(x)for x in tri.round(4)))for tri in np.array(row['caras_nuevas'],dtype='f').astype(float))
 for j,(u,v)in enumerate(zip(a.lods,b.lods)):
  assert u.resolution==v.resolution and set(u.textures)==set(v.textures)
  if j==0:
   assert firma(u)+nuevas==firma(v),(n,j,len(u.faces),len(v.faces))
  else:
   assert u.textures==v.textures and firma(u)==firma(v) and u.named_properties==v.named_properties,(n,j)
   assert [list(t.vertex_indices)for t in u.faces]==[list(t.vertex_indices)for t in v.faces],(n,j)
   assert np.array_equal([xyz(p)for p in u.vertices],[xyz(p)for p in v.vertices]),(n,j)
 if row['remates']:
  edges=laterales(b.lods[0])
  for lado in row['perfiles']:
   for x,y in pairwise([tuple(q)for q in np.asarray(lado).round(4)]):
    assert edges[x,y]==edges[y,x]>0,(n,x,y,edges[x,y],edges[y,x])
 # Extraer los vértices efectivamente compilados para contrastar las normales. La misma posición y orientación del MLOD han de estar en el ODOL.
 if row['acabado']['caras']:
  src=ff.py.P3D(io.BytesIO((root/'project/rail'/n).read_bytes())).lods[0]
  npob=len(src.faces)-len(row['caras_nuevas'])
  points=np.array([p.coords for p in src.points])
  normals=np.array(src.facenormals)
  verts=[v for f in src.faces[:npob]if f.texture==ff.GRAVEL for v in f.vertices]
  origv=points[[v.point_index for v in verts]]
  origdir=normals[[v.normal_index for v in verts]]
  top=b.lods[0]
  newv=np.array([xyz(q)for q in top.vertices])
  newdir=np.array([xyz(q)for q in top.normals])
  d,ix=cKDTree(np.hstack([newv*20,newdir])).query(np.hstack([origv*20,origdir]))
  error=leng(newv[ix]-origv)
  assert error.max()<.00002
  diferencia=leng(unt(newdir[ix])-unt(origdir))
  angulo=np.degrees(2*np.arcsin(diferencia*.5))
  row['error_normal_grados']=[np.median(angulo),np.percentile(angulo,95),angulo.max()]
  row['peor_posicion_m']=error.max()
  row['peor_normal']=int(np.argmax(angulo))
 norm=[np.array([xyz(q)for q in lod.normals],float)for lod in [a.lods[0],b.lods[0]]]
 def cuenta(k):return int(np.sum((k[:,1]<-.986)&(k[:,1]>-.999)))
 return dict(row,actual=code(dest),coincidencia=True,bytes=[len(antes0),len(dest)],vertices_lod0=[len(k)for k in norm],normales_suaves=[cuenta(k)for k in norm],rodadura=len(b.lods[-1].faces))
def ensayo(root,modelos):
 pref=root/'project/rail';pref.mkdir(exist_ok=True,parents=True)
 if not(root/'fuentes.json').exists():
  dic={}
  for i,n in enumerate(modelos):
   b,row=fabricar(n)
   if row is not None:
    put(pref/n,b);dic[n]=row
   if i%100==0:print('preparadas',i+1,flush=True)
  save(root/'fuentes.json',dic)
 else:dic=read(root/'fuentes.json')
 assert set(k.name for k in pref.glob('*.p3d'))==set(dic)
 if not(root/'native').exists():compilador(root)
 res={}
 for i,(n,r)in enumerate(dic.items()):
  res[n]=comprobar(root,n,r)
  if len(dic)<11:print(n,res[n]['acabado'],res[n]['vertices_lod0'],res[n]['normales_suaves'],res[n]['bytes'],flush=True)
  elif i%100==0:print('verificadas',i+1,flush=True)
 total=dict(piezas=len(res),bytes=np.sum([p['bytes']for p in res.values()],0),vertices=np.sum([p['vertices_lod0']for p in res.values()],0),
  alas=sum(p['remates']for p in res.values()),suaves=np.sum([p['normales_suaves']for p in res.values()],0),caras=sum(len(p['caras_nuevas'])for p in res.values()),
  rodadura=sum(p['rodadura']for p in res.values()))
 print(total,flush=True)
 v=[(u['error_normal_grados'][2],n)for n,u in res.items()if 'error_normal_grados'in u]
 print('Máximos angulares',sorted(v,reverse=True)[:4],flush=True)
 if len(dic)>10:
  assert total['alas']==384
  save(root/'medicion.json',dict(compiler=binhash,objetos=res,totales=total))
 # Aceptar hasta un grado de error por la cuantización y unión de normales del formato nativo en una inclinación de 26,565 grados.
 assert max(v)[0]<1.
 save(root/'obra.json',dict(compiler=binhash,objetos=res,totales=total))
if __name__=='__main__':
 prueba=['cal_018_000.p3d','cal_076_005.p3d','cal_000_000.p3d','cal_068_004.p3d','cal_002_006.p3d','jct_003.p3d','cal_000_002.p3d']
 ensayo(D/sys.argv[1],prueba if 'muestra'in sys.argv else list(reg))
