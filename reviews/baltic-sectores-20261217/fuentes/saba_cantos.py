from saba_rapido import *
def volumen(lod,p,tris,j):
 # Volumen convexo compartido. La cara superior usa los mismos vértices en geometría, Roadway y vista.
 py=ff.py
 centro=p.mean(0);ix=len(lod.points)
 for a in p:
  b=py.Point();b.coords=tuple(a);b.mass=1;lod.points.append(b)
 sel=py.Selection(lod.points,lod.faces);acum=0.
 lados=np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]])
 a,b=np.unique(np.sort(lados,1),axis=0,return_counts=True)
 assert np.all(b==2)and len(a)*2==len(np.unique(lados,axis=0))
 for ind in tris:
  t=p[ind];n=np.cross(t[1]-t[0],t[2]-t[0])
  assert n@(t.mean(0)-centro)<0
  l=len(lod.facenormals);lod.facenormals.append(tuple(n/np.linalg.norm(n)))
  f=py.Face(lod.points,lod.facenormals)
  for v in ind:
   d=py.Vertex(lod.points,lod.facenormals);d.point_index=int(ix+v);d.normal_index=l;d.uv=(0.,0.)
   f.vertices.append(d);sel.points[lod.points[d.point_index]]=1
  lod.faces.append(f);sel.faces[f]=1
  acum+=np.dot(t[0]-centro,np.cross(t[1]-centro,t[2]-centro))/6.
 assert acum<0
 lod.selections[f'Component{j:04d}']=sel
 return -acum
def contenido(root,t,e,r,rocks,envolver=False):
 py=ff.py;add_mesh,add_prism=ensamble();m=py.P3D()
 for res in (1,1e13,1e15,3e15):
  lod=py.LOD();lod.resolution=res;m.lods.append(lod)
 vis,g,mem,rw=m.lods
 vis.properties.update(lodnoshadow='1')
 g.properties.update({'damage':'no','class':'pond','autocenter':'0'})
 a,b=prim()
 def poner(l,trs,tex,mt='',esc=4.8,gr=False):
  p,ix=np.unique(trs.reshape(-1,3),axis=0,return_inverse=True)
  uv=(p-org)[:,::2]/[esc,esc if esc==16. else -esc]
  uv1=None
  if gr:
   uv=p[:,::2]/[4.8,-4.8]-np.round(np.array([4803.,5379.])/[4.8,-4.8])
   uv1=(p[:,::2]-[4803.,5379.])/[64.,-64.]+.5
   assert uv1.min()>.025 and uv1.max()<.975
  add_mesh(l,p-org,ix.reshape(-1,3),texture=tex,material=mt,upward_normal=l==rw,uv=uv,uv1=uv1)
 poner(vis,np.vstack([a,e]),r'dz\data\data\normalmap1_dxt5.paa',r'dz\water\ponds\data\pond_moss_1.rvmat',16.)
 poner(rw,np.vstack([b,e]),r'dz\surfaces\data\roadway\water_ext.paa','',16.)
 poner(vis,r,ff.GRAVEL,mat.replace('/','\\'),gr=True)
 poner(rw,r,ff.BED)
 dh=r[:,:,1]-suelo(r[:,:,::2].reshape(-1,2),t).reshape(len(r),-1)
 dep=np.maximum(.36,dh.max(1)+.14);assert max(dep)<1.9 and len(r)+len(rocks)<4094
 for j,(f,d)in enumerate(zip(r,dep)):add_prism(g,f-org,j+1,depth=d)
 aux=[]
 ref=ns[ob['model'][np.flatnonzero(ob['ids']==16820633).item()]]
 ab=od.ODOL.from_bytes(recurso(ref),strict=True).lods[0]
 for j,(p,idx,pos,vol,enc)in enumerate(rocks):
  tipo='stone_tex_'+str((int(j//2)+1)%2+1)
  tex,=[q for q in ab.textures if tipo in q];mt,=[q.material_name for q in ab.materials if tipo in q.material_name]
  assert (ff.P/tex).exists()and (ff.P/mt).exists()
  ij=idx[pos];kept,ik=np.unique(ij,return_inverse=True);pts=p[kept]-org
  uv=pts[:,::2]/(1.34+.23*((j*1.72)%1))+[j%3*.27,-j%5*.11]
  uv[:,1]-=.71*pts[:,1]
  if envolver:
   # Proyectar desde el centro del canto. Las caras casi verticales reciben más espacio de textura.
   xz=pts[:,::2];radial=xz-xz.mean(0);angulo=j*1.758
   giro=np.array([[np.cos(angulo),np.sin(angulo)],[-np.sin(angulo),np.cos(angulo)]])
   uv=(radial+unit(radial)*(.44*(pts[:,1].max()-pts[:,1]))[:,None])@giro/(1.58+.47*((j*1.72)%1))+[j%3*.24,-j%5*.107]
  add_mesh(vis,pts,ik.reshape(-1,3),tex,mt,uv=uv)
  pieza=p[ij];aux.append(pieza)
  poner(rw,pieza,ff.BED)
  v=volumen(g,p-org,idx,len(g.selections)+1)
  assert abs(v-vol)<1.e-6
 bound=np.max(abs(np.vstack([r,e,a,b]+aux).reshape(-1,3)-org),0);bound[1]+=max(dep)+.05
 for l in (vis,mem):
  for signs in [(-1,-1,-1),(-1,1,1),(1,1,-1),(1,-1,1)]:
   pt=py.Point();pt.coords=tuple(bound*signs);l.points.append(pt)
 return m,np.vstack(aux)
def refirma(data,t,e,r,z,sg):
 md=od.ODOL.from_bytes(data,strict=True)
 assert not md.lod_errors and len(md.lods)==4
 cen=np.array(xyz(md.model_info.bounding_center));assert abs(cen).max()<.00003,cen
 out=lector_modelos()(md,ob['matrix'][uid].reshape(4,3).astype(float),nombre)
 l=md.lods[0]
 assert mat.replace('/','\\') in [m.material_name for m in l.materials]
 ix=[u for se in l.sections if se.texture_index>=0 and 'stone_tex' in l.textures[se.texture_index].lower() for u in se.get_face_indices(l.faces)]
 assert len(ix)==len(z)
 pu=np.array([xyz(q)for q in l.vertices],float)+org
 cantos=pu[np.array([l.faces[k].vertex_indices for k in ix])]
 a,b=prim();refs=dict(vista=np.vstack([a,e]),agua=np.vstack([b,e]),gravaV=r,grava=np.vstack([r,z]),piedras=z)
 out['piedras']=cantos
 # Redondear las referencias a la misma precisión de almacenamiento que el recurso empaquetado.
 for k,refer in refs.items():
  assert len(refer)==len(out[k]),(k,len(refer),len(out[k]))
  def signo(arr):
   return Counter(tuple(sorted(tuple(x)for x in q))for q in (arr-org).astype('f'))
  assert not (signo(refer)-signo(out[k])),(k,len(signo(refer)-signo(out[k])))
  assert k not in ('agua','vista')or not (clave(a if k=='vista'else b)-clave(out[k]))
 print('ODOL',Path(nombre).name,len(data),cen,[len(l.faces)for l in md.lods],flush=True)
 sg.update(actual=code(data),caras=[len(l.faces)for l in md.lods])
 return out
def finalizar(root):
 t,w,r=viejo();e=agua_viva(t,w,r);v=np.vstack([prim()[0],e])
 rocas=cantos(t,v,r);tr=estudiar(t,v,r,rocas)
 assert min(q['paso_min']for q in tr)>2.02 and min(q['prof_min']for q in tr)>.16
 encaje=max(p[-1] for p in rocas)
 assert encaje<-.09
 g=peso(root,t,v,r);m,z=contenido(root,t,e,r,rocas)
 n=Path(nombre).name;path=root/'native/output'/n
 buf=io.BytesIO();m.write(buf);f=put(root/'project/rail'/n,buf.getvalue())
 sg=dict(ruta=nombre,id=oid,origen=org,anterior=sha0,agua_original=len(prim()[0]),lamina=len(e),grava=len(r),mlod=sha(f),relieve=code(t.tobytes()),cantos=len(rocas),caras_piedra=len(z),paso=tr,enterradas_m=-encaje)
 if not path.exists():compilador(root)
 o=refirma(path.read_bytes(),t,e,r,z,sg)
 np.savez(root/'salida.npz',**o);np.save(root/'terreno.npy',t)
 save(root/'obra.json',dict(compiler=binhash,objetos={n:sg},acabado=g))
if __name__=='__main__':finalizar(D/sys.argv[1])
