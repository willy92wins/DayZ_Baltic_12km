from pie_grava import *
juntas=dict(grupos_lote())
pies=defaultdict(list)
resultados={}
for numero,grupo in juntas.items():
 for ini,fin,h0 in grupo:
  faldas,margen,_=vuelo(ini,fin,h0)
  resultados[numero]=max(resultados.get(numero,-10),margen)
  for datos,normales,owner in faldas:pies[owner].append((datos,normales))
assert sum(len(f)-1 for k in pies.values()for f,h0 in k)==510 and max(resultados.values())<-.027
def paramento(l,n,origen):
 # Reservar el hormigón continuo para las zapatas. Repetirlo a escala de obra sin los agujeros negros del atlas.
 total=0
 for f in l.faces:
  if f.texture!=ff.CON:continue
  t=vertex(l,f)
  norm=unit(np.cross(t[1]-t[0],t[2]-t[0]))
  eje=np.argmax(abs(norm))
  xz=[2,1]if eje==0 else [0,2]if eje==1 else [0,1]
  scale=3.12
  uv=(t[:,xz]+np.remainder(origen[xz],scale))/scale
  uv[:,1]*=-1.
  assert abs(cruza(uv[1]-uv[0],uv[2]-uv[0]))>1.e-7,(n,t)
  f.texture=hormigon
  for v,k in zip(f.vertices,uv):v.uv=tuple(k)
  total+=1
 return total
def contorno(l,n,org):
 caras=[];defecto=[];esquinas=[]
 for p,a,b in juntas.get(n,[]):
  datos,norm,es=unir(p,a,b)
  caras.append(nueva(l,datos,norm,org));defecto.extend(es)
  for k,end0 in [(0,a),(-1,b)]:
   t0=datos[k,1:]-org
   delta=np.max(abs(t0.astype('f').astype(float)+org-np.asarray(end0['p'])))
   assert delta<.00002
   esquinas.append(dict(enlace=end0['nombre'],p=t0,error=delta))
 for datos,normales in pies.get(n,[]):caras.append(extender(l,datos,normales,org))
 return np.vstack(caras)if caras else np.empty((0,3,3)),defecto,esquinas
def cuenta_caras(l):
 out=Counter()
 for sec in l.sections:
  assert sec.texture_index>=0
  out[l.textures[sec.texture_index]]+=len(list(sec.get_face_indices(l.faces)))
 assert sum(out.values())==len(l.faces)
 return out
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
  ff.block(l,pts,tr,ff.CON if bastion else ff.GRAVEL,uv,orient=dir0)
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
 ext,dif,extremos=contorno(f.lods[0],n,origin)
 tri=np.vstack([tri,ext]);res['hormigon']=paramento(f.lods[0],n,origin)
 cuenta=Counter(q.texture for q in f.lods[0].faces)
 assert ff.CON not in cuenta
 if len(dif):res.update(puntos=len(dif),alto_previo=max(dif),alto=resultados[n],tramos=len(extremos)//2)
 res["faldones"]=sum(len(f)-1 for f,_ in pies.get(n,[]))
 if not len(tri)and not res['caras'] and not res['hormigon']:return None,None
 buf=io.BytesIO();f.write(buf);b=buf.getvalue()
 return b,dict(ruta=world+'/via/'+n,anterior=antes['modelos'][n]['actual'],fuente_mlod=code(old),mlod=code(b),acabado=res,caras_nuevas=tri,perfiles=alas,remates=len(alas),anillos=extremos,texturas=cuenta)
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
  assert u.resolution==v.resolution
  if j==0:
   assert cuenta_caras(v)==Counter(row["texturas"]),(n,cuenta_caras(v),row["texturas"])
   assert firma(u)+nuevas==firma(v),(n,j,len(u.faces),len(v.faces))
  else:
   assert u.textures==v.textures and firma(u)==firma(v) and u.named_properties==v.named_properties,(n,j)
   assert [list(t.vertex_indices)for t in u.faces]==[list(t.vertex_indices)for t in v.faces],(n,j)
   assert np.array_equal([xyz(p)for p in u.vertices],[xyz(p)for p in v.vertices]),(n,j)
 if row['anillos']:
  edges=laterales(b.lods[0])
  for arco in row['anillos']:
   for x,y in pairwise([tuple(q)for q in np.asarray(arco['p'],dtype='f').astype(float).round(4)]):
    assert edges[x,y]+edges[y,x]>0,(n,x,y)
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
  verts=[v for f in src.faces if f.texture==ff.GRAVEL for v in f.vertices]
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
 total.update(tramos=sum(p["acabado"].get("tramos",0)for p in res.values()),hormigon=sum(p["acabado"]["hormigon"]for p in res.values()),peor_enlace=max((a["error"]for p in res.values()for a in p["anillos"]),default=0))
 if len(dic)>10:
  assert set(reg)-set(dic)=={"neva_33b.p3d","neva_33c.p3d"} and sum(p["acabado"]["faldones"] for p in res.values())==510 and total["tramos"]==94 and total["peor_enlace"]<.00002
  assert total['alas']==384
  save(root/'medicion.json',dict(compiler=binhash,objetos=res,totales=total))
 # Aceptar hasta un grado de error por la cuantización y unión de normales del formato nativo en una inclinación de 26,565 grados.
 assert max(v)[0]<1.
 save(root/'obra.json',dict(compiler=binhash,objetos=res,totales=total))
if __name__=='__main__':
 prueba=['cal_018_000.p3d','cal_076_005.p3d','cal_000_000.p3d','cal_068_004.p3d','jct_003.p3d','cal_071_001.p3d','cal_069_006.p3d','cal_071_002.p3d','jct_033.p3d','neva_33b.p3d']
 ensayo(D/sys.argv[1],prueba if 'muestra'in sys.argv else list(reg))
