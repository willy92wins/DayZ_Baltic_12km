from mezcla51 import *
import gc
from scipy.spatial import cKDTree
def simil(a,b):
 if len(a)!=len(b):return -1
 if len(a)==0:return 0.
 # Se permite un desplazamiento cíclico del primer vértice, no un cambio de orientación.
 def direct(a,b):
  t=np.vstack([np.roll(a,k,axis=1)for k in range(3)]).reshape(-1,9)
  d,j=cKDTree(t,leafsize=16).query(b.reshape(-1,9),p=np.inf)
  return float(np.max(d))
 return max(direct(a,b),direct(b,a))
def oriented(i):
 a=[v.copy()for v in nueva(i)]
 for j,ar in enumerate(a):
  if i not in c25 and not (i in adopta and j in [1,3]):
   if j not in [0,2]or len(overlay(i))==0:continue
   ar=ar[-len(overlay(i)):]
  flip=np.cross(ar[:,1]-ar[:,0],ar[:,2]-ar[:,0])[:,1]<0. # Orden del ODOL nativo tras Binarize
  ar[flip]=ar[flip,::-1]
 return a
def reimport(i,root):
 file=root/'native/output'/Path(model(i)).name
 b=file.read_bytes();o=od.ODOL.from_bytes(b,strict=True)
 assert not o.lod_errors and len(o.lods)==len(odol(i).lods)
 return o,b
def verify_one(root,i,row):
 o,b=reimport(i,root)
 ref=odol(i)
 assert row['antes']==code(data(model(i))) and row['mlod']==sha(root/'project/tramos'/Path(model(i)).name)
 assert pesos.replace('/','\\').encode()in b.lower()
 r=row.copy()
 try:
  r['despues']=code(b)
  r['desfase_centro_m']=float(np.max(abs(xyz(o.model_info.bounding_center)-xyz(ref.model_info.bounding_center))))
  top=geom(i,o)
  np.savez(root/'geo'/(str(i)+'.npz'),*top)
  r['caras_esperadas']=list(map(len,nueva(i)))
  r['caras_publicadas']=list(map(len,top))
  r['distancias_m']=[simil(a,t)for a,t in zip(oriented(i),top)]
  if i not in c25 and i not in adopta:
   eq=[]
   for n,(a1,a2)in enumerate(zip(ref.lods,o.lods)):
    if n==0:
     def excluded(t):return not (visual(t)or agua(t)or 'leaf' in t or 'grass'in t or 'plant'in t)
    elif n==len(o.lods)-1:
     def excluded(t):return not (car(t)or pond(t))
    elif 'nuevos' in r and n==len(o.lods)-3:continue
    elif i==16831530 and n==len(o.lods)-3:continue
    else:
     def excluded(t):return True
    if not len(a1.faces)and not len(a2.faces): continue
    aa=triangles(i,a1,excluded);bb=triangles(i,a2,excluded)
    if len(aa)or len(bb):eq.append([n,len(aa),len(bb),simil(aa,bb)])
    if i==19400239:
     ta=triangles(i,a1,lambda t:True);tb=triangles(i,a2,lambda t:True)
     ta=ta[np.max(ta[:,:,1],axis=1)>4.5];tb=tb[np.max(tb[:,:,1],axis=1)>4.5]
     if len(ta):eq.append([n+100,len(ta),len(tb),simil(ta,tb)])
   r['otras_caras']=eq
  k=familias[i];l=o.lods[0]
  fs=[f for s in l.sections if s.material_index>=0 and l.materials[s.material_index].material_name.lower().replace('\\','/')==capa for f in sel(l,s)]
  r['n_asignadas']=len(fs)
  assert len(fs)>0
  vv0=np.unique([j for f in fs for j in f.vertex_indices])
  verts=np.array([xyz(q)for q in l.vertices])[vv0]+pose(i)[3]
  u0,u1=[np.array(u.uv_data).reshape(-1,2)[vv0]for u in l.uv_sets]
  x,z,width=meseta(k)
  proj=verts[:,::2]/[4.8,-4.8]-np.round(np.array([x,z])/[4.8,-4.8])
  fine=np.max(abs(proj-u0))*4.8
  xy=(u1*dim-tilepos(k))/N
  position=[x,z]+(xy-.5)*[width,-width]
  delta=np.max(abs(position-verts[:,::2]))
  r.update(error_uv_m=[float(fine),float(delta)],lods=[len(l.faces)for l in o.lods])
  return r
 finally:del o
def alerts(r):
 x=r['distancias_m'];q=[e[3]for e in r.get('otras_caras',[])]
 return min(x+q)<0 or max(x+q)>.00004 or r['desfase_centro_m']>.00004 or max(r['error_uv_m'])>.03 or r['n_asignadas']!=r['asignados']
def check(root,ids):
 aplicar()
 rows=read(root/'fuentes.json')
 assert set(rows)==set(map(str,familias))
 for n in ('geo','verificadosODOL'):(root/n).mkdir(exist_ok=True)
 d={}
 for i in ids:
  f=root/'verificadosODOL'/(str(i)+'.json')
  if f.exists():r=read(f)
  else:
   r=verify_one(root,i,rows[str(i)])
   save(f,r)
  d[i]=r
  if alerts(r):
   print(i,'avisos',r['caras_esperadas'],r['caras_publicadas'],np.round(r['distancias_m'],6),r['desfase_centro_m'],[r['asignados'],r['n_asignadas']],np.round(r['error_uv_m'],5),r.get('otras_caras'),flush=True)
  elif len(d)%15==0:print(len(d),'ok',flush=True)
  if len(d)%10==0:gc.collect()
 print('Controles',len(d),'revisar',len([i for i,r in d.items()if alerts(r)]),flush=True)
if __name__=='__main__':check(D/sys.argv[1],list(map(int,sys.argv[2:])) or list(familias))
