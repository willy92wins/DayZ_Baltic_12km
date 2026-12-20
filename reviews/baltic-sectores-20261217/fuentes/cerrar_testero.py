from testeros import *
fuente=read(D/'testeros.json')
def cargar_pieza(n):
 path,(m,d)=ruta(n);prev=code(recurso(path))
 if n in [x[0]for x in fuente['diferencias']]:
  with zipfile.ZipFile(M/'edicion'/A['archivo_edicion'])as f:
   a=f.read('mlod/'+path);b=f.read('odol/'+path)
  assert code(b)==prev
  return a,b,prev
 if n in primero:assert sha(m)==primero[n]['mlod']and sha(d)==primero[n]['actual']and prev==primero[n]['anterior']
 else:assert sha(d)==prev
 return m.read_bytes(),d.read_bytes(),prev
def cerrar(lod,datos,ficha):
 # Coser los tres bordes abiertos en sentido inverso. En un puente, remeter el centro 28 mm dentro de la tierra para no duplicar la chapa de acero.
 original=remates(lod)
 assert len(original)==len(datos)
 agregados=[]
 for (c,lados),datos_clave in zip(original,datos):
  assert np.max(abs(np.array(lados)+ficha['origin']-datos_clave['cantos']))<.0003
  openbridge=datos_clave['puente']
  par,=[f for f in lod.faces if f.texture==ff.CON and len(f.vertices)==4 and cara(f,vertex(lod,f))and leng(np.mean(vertex(lod,f)[vertex(lod,f)[:,1].argsort()][-2:],0)-c)<.0001]
  cp=vertex(lod,par)
  axial=unit(lados[1][1]-lados[0][1])
  def uv(p):
   # Continuidad de la superficie frontal con las dos alas, sin muestrear el borde negro del atlas de hormigón.
   return np.array([.256+(p-c)@axial*(.395/5.78),.151+.748*np.minimum(1.,np.maximum(0,(c[1]-p[1])/(c[1]-cp[:,1].min())))])
  for f,z in zip(par.vertices,cp):f.uv=tuple(uv(z))
  for ps in lados:
   ny=np.cross(ps[1]-ps[0],ps[2]-ps[0]);normal=unit(ny)
   assert abs(normal[1])<.0001
   t=np.vstack([ps,ps.mean(0)+normal*.028]) if openbridge else ps
   triangles=[(0,1,3),(1,2,3),(2,0,3)] if openbridge else [(0,1,2)]
   tex=np.array([uv(p)for p in t])
   assert tex[:,0].min()>.053 and tex[:,0].max()<.46
   off=len(lod.faces)
   ff.block(lod,t,triangles,ff.CON,tex,orient=-normal)
   for f in lod.faces[off:]:
    tri=vertex(lod,f);orient=np.dot(np.cross(tri[1]-tri[0],tri[2]-tri[0]),normal)
    assert orient>.002;agregados.append(tri)
 return np.array(agregados)
def autoria2(root):
 src=root/'project/rail';src.mkdir(parents=True,exist_ok=True)
 dat={};inv=inventario()
 for i,(n,r)in enumerate(fuente['tapas'].items()):
  a,b,s=cargar_pieza(n);v=primero.get(n,dict(ruta=ruta(n)[0],anterior=s,anterior_visual=s))
  model=ff.py.P3D(io.BytesIO(a));cambios=[]
  for j,l in enumerate(model.lods[:3]):
   cambios.append(cerrar(l,r,inv[n]))
  assert np.array_equal(cambios[0],cambios[1])and np.array_equal(cambios[0],cambios[2])
  f=io.BytesIO();model.write(f);p=put(src/n,f.getvalue())
  dat[n]=dict(v,mlod=sha(p),desde_mlod=code(a),desde_odol=code(b),rellenos=cambios[0],cierres=len(r))
  if (i+1)%10==0:print('cerrados',i+1,flush=True)
 save(root/'fuentes.json',dat)
 print('cerradas',len(dat),sum(w['cierres']for w in dat.values()),'caras por nivel',sum(len(w['rellenos'])for w in dat.values()),flush=True)
def laterales(lod):
 p=np.array([xyz(q)for q in lod.vertices],float)
 out=Counter()
 for face in lod.faces:
  a=[tuple(v)for v in p[list(face.vertex_indices)].round(4)]
  out.update(list(pairwise(a+[a[0]])))
 return out
def validar2(root):
 data=read(root/'fuentes.json')
 out={};i=0
 for n,d in data.items():
  a,b,s=cargar_pieza(n)
  assert d['desde_odol']==code(b)and d['desde_mlod']==code(a)and d['anterior']==s
  fd=root/'native/output'/n;dest=fd.read_bytes()
  u,v=[od.ODOL.from_bytes(raw,strict=True)for raw in (b,dest)]
  assert not u.lod_errors and not v.lod_errors and len(u.lods)==len(v.lods)==6
  assert abs(np.array(xyz(u.model_info.bounding_center))-np.array(xyz(v.model_info.bounding_center))).max()<.000003
  fx=Counter(tuple(sorted(tuple(x)for x in tri.round(4)))for tri in np.array(d['rellenos'],dtype='f').astype(float))
  for j,(old,new)in enumerate(zip(u.lods,v.lods)):
   assert old.resolution==new.resolution
   if j>=3:
    assert old.textures==new.textures and firma(old)==firma(new)
   else:
    assert firma(old)+fx==firma(new),(n,j,len(old.faces),len(fx),len(new.faces))
    bs=laterales(new)
    for post in fuente['tapas'][n]:
     for tri in post['cantos']:
      t=[tuple(q)for q in (np.array(tri)-inventario_pos[n]['origin']).round(4)]
      for x,y in pairwise(t+[t[0]]):
       assert bs[x,y]==bs[y,x]>0,(n,j,x,y,bs[x,y],bs[y,x])
  i+=1
  out[n]=dict(d,actual=code(dest),coincidencia=True,caras=[len(q.faces)for q in v.lods],coincidencia_de='Física, memoria y superficie, además de todas las caras iniciales de vista')
  if i%10==0:print('confirmados',i,flush=True)
 for n,r in primero.items():
  if n in out:continue
  for k,key in (('native/output','actual'),('project/rail','mlod')):
   p=via/k/n;q=root/k/n
   if not q.exists():os.link(p,q)
   assert sha(q)==r[key]
  out[n]=r
 print('total',len(out),'testeros',sum(x.get('cierres',0)for x in out.values()),'conservados',len(primero),flush=True)
 save(root/'obra.json',dict(compiler=binhash,objetos=out))
if __name__=='__main__':
 root=D/sys.argv[1]
 inventario_pos=inventario()
 if not(root/'fuentes.json').exists():autoria2(root)
 if not(root/'native').exists():compilador(root)
 validar2(root)
