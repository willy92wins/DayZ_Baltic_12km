from vanos import *
def mover(h,p,ix,dy,gravel=True):
 q=points(h)+p
 changed=set()
 for j in ix:
  if abs(dy[j])>1.e-6:
   v=h.points[j];v.coords=tuple(np.array(v.coords)-[0,dy[j],0])
   changed.add(j)
 q=points(h)+p
 norms=defaultdict(list)
 if gravel:
  for f in h.faces:
   ids=[u.point_index for u in f.vertices]
   if changed.isdisjoint(ids):continue
   b=q[ids];a=normal(np.cross(b[1]-b[0],b[2]-b[0]))
   if a@a<.995:continue
   for u in f.vertices:
    n=u.normal_index;norms[n].append(a if np.dot(a,h.facenormals[n])>=0 else -a)
  for n,a in norms.items():
   v=normal(np.sum(a,axis=0))
   if v@v>.998:h.facenormals[n]=tuple(v)
 return len(changed)
def unir(d):
 cat=catalogo()
 if not (d/'project').exists():preparo(d)
 out={}
 for i in [16830688,zt]:
  r=cat[i];m=py.P3D(io.BytesIO(arch(r,True).read_bytes()))
  p=pose(i)[3] if 'path'in r else origen(i)
  changes=[]
  for j,h in enumerate(m.lods):
   if j==2:continue
   if i==zt and j!=0:continue
   t=points(h)+p;x,y,z=t.T
   ix=set(k.point_index for f in h.faces if 'gravel'in f.texture or 'stone_tex' in f.texture or j==1 or (j==3 and 'water'not in f.texture) for k in f.vertices)
   assert not any(k.point_index in ix for f in h.faces if 'water_ext'in f.texture or 'normalmap'in f.texture or 'flowmap'in f.texture for k in f.vertices)
   if i==16830688:
    # Eliminar el resto de relleno que emerge por encima de la grava del mundo.
    dy=.256*fade((x-1429.12)/.98)*fade((z-1149.27)/1.32)
    if j==0:
     for f in h.faces:
      if 'normalmap'in f.texture:
       for k in f.vertices:k.uv=tuple((t[k.point_index,::2]-origen(zt)[::2])/16.)
   else:
    # Suavizar el lomo de grava sumergida solo en el canal, por encima del contacto original.
    dy=(.157+.012*np.sin(2*x))*np.exp(-((z-1152.75)/.77)**2)
    dy*=fade((x-1425.8)/1.18)*fade((1430.45-x)/1.12)
    dy+=.072*fade((x-1429.5)/.83)*fade((1431.3-x)/.68)*fade((z-1151.96)/.57)*fade((1154.22-z)/.9)
   changes.append(mover(h,p,ix,dy,j==0))
  params={k:v for k,v in r.items() if k in ['path','world_space','matas','cauce']}
  out[i]=save_model(d,i,m,ajustes=changes,**params)
 finish(d,out)
def comprobar(d):
 a=catalogo();b=catalogo([d.name])
 x,z=np.meshgrid(np.arange(1425,1433,.035),np.arange(1149,1156,.035))
 q=np.c_[x.ravel(),z.ravel()]
 def sig(t):return sorted(tuple(x)for x in t.reshape(len(t),9))
 for i in (zt,16830688):
  for k in ('vista','agua'):
   assert sig(objnew(i,a[i])[k])==sig(objnew(i,b[i])[k]),(i,k)
 area={}
 for key,c in [('antes',a),('despues',b)]:
  def sample(k):return lamina(np.vstack([objnew(i,c[i])[k] for i in (zt,16830688,16817686)]),q)
  agua=sample('vista');v=sample('gravaV');g=suelo1(q)
  cover=(q[:,0]>1429.81)&(q[:,1]<1153.74)&(q[:,1]>1150.7)
  cape=(v>g+.005)&(v>agua)&cover
  hit=(np.abs(q[:,0]-1428)<.6)&(q[:,1]>1151.9)&(q[:,1]<1153.57)
  depth=agua-np.maximum(v,g)
  area[key]=dict(parche_m2=float(cape.sum()*.035**2),sobresale_m=float((v-g)[cape].max(initial=0)),profundidad=float(depth[hit].min()),n=int(hit.sum()))
  if key=='antes':old=depth
  else:assert np.min(depth-old)>-.0001
 print(area)
 assert area['despues']['parche_m2']<area['antes']['parche_m2']*.15
 save(d/'estado.json',area)
if __name__=='__main__':
 d=D/sys.argv[1]
 if not (d/'resultado.json').exists():unir(d)
 pasoT();comprobar(d)
