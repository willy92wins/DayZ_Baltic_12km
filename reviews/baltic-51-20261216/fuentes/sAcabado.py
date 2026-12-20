from sParcelas import *
from sBTaller import material,blank,couple,tria,pooltex,poolmat,rw,rm,arena,patch,volumen,points,brotes,piedrasL,vertices,setbounds,cerrar
from secciones import native
from sBLector import real
import gc
assets=read(out/'plan.json')
@lru_cache(140)
def aporte(i):
 f=out/f'aportes/{i}.npy'
 p=assets[str(i)];assert sha(f)==p['sha'] and donor[i]==p['sector']
 t=np.load(f)
 # La cuantificación a las coordenadas del mundo puede volver colineales
 # tres puntos limítrofes. No extruir caras de superficie nula en planta.
 keep=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,1]!=0.
 assert sum(~keep)=={16819580:5,16817686:2}.get(i,0)
 return t[keep]
def viva(i):
 if str(i)not in assets:return desde(i)
 g,w,t,u=prev(i)
 q=aporte(i)
 return np.vstack([g,q]),w,np.vstack([t,q]),u
def alrededor(x,z,r):
 add=con_base(x,z,r)
 if x<1500. and z<1210.:add=[*add,16830688]
 return sorted(set(add+list(map(int,assets))))
@lru_cache(3)
def entornoP(k):
 x,z,L=mes(k)
 n=min(int(np.ceil(L/.081)),1015)
 ids0=alrededor(x,z,L*.5+.7)
 d=scene(x,z,L,n,viva,ids0)
 wet=(d['w']>d['h']+.004)|(d['u']>d['j']+.004)
 return d,edt(~wet)*d['step'],defend(x,z,L*.71+2.)
def ramal(i,k,h,p,t):
 if not len(t):return 0,{}
 rng=np.random.default_rng(i+9961)
 # Evaluar en el ensamblaje completo, no sobre un cauce aislado.
 d,ms,guard=entornoP(k)
 seq=np.arange(len(t));rng.shuffle(seq)
 samples=np.einsum('ij,ijk->ik',rng.dirichlet(np.ones(3),len(t)),t[seq])
 x,y,z=samples.T
 local=lambda q:eval2(d,q,x,z)
 top=local(d['h']);w=local(d['w']);u=local(d['u'])
 dist=local(ms)
 gate=.40*np.cos(.92*x-1.42*z)+.27*np.cos(.923*z-.88*x)+.21*np.cos(1.34*x+.76*z)+.20*np.cos(3.35*x-1.17*z)
 mask=~sh.intersects_xy(guard.buffer(.413),x,z)if not guard.is_empty else np.ones_like(x,dtype=bool)
 soil=(y>alturas(x,z)-.014)&(abs(top-y)<.044)&(y>w+.029)&(y>u+.024)&mask
 spread=1.98+.43*np.sin(1.38*x-.71*z)
 ix=np.flatnonzero(soil&(dist>.179)&(dist<spread)&(gate>-.172))
 chosen=[];limit=int(np.ceil(len(t)*(.041 if k in ('ORE3','ORE4','MGAS')else .092)))
 for j in ix:
  if len(chosen)>=limit:break
  q=samples[j]
  if chosen and np.min(lens(np.array(chosen)[:,::2]-q[::2]))<.187:continue
  chosen.append(q)
 count=int(brotes(h,p,chosen,i))
 # Conservamos claros y pequeños grupos fuera de la rodadura, calzados en la
 # superficie compuesta. Los cauces de gran anchura no reciben cantos de orilla aquí.
 if k not in ('TI','T102','TOS1','SABA','ZB','MGC','VRUDA')or len(t)<124:return count,{}
 free=(y>alturas(x,z)-.009)&(abs(top-y)<.023)&mask
 picks=np.flatnonzero(free&(dist<.95)&(w-y<.058)&(gate<.067))
 spots=[]
 for j in picks:
  if len(spots)>=int(round(len(t)/97.)):break
  a=float(rng.uniform(.064,.184))
  if any(np.linalg.norm(samples[j,::2]-np.array([v[0],v[2]]))<.91*(v[3]+a)for v in spots):continue
  spots.append([*map(float,samples[j]),a])
 if not spots:return count,{}
 v=np.array(spots)[:,::2]
 cen=(v.min(0)+v.max(0))*.5
 half=np.max(abs(v-cen))+.511
 ids0=set(reach(*cen,half))|set(alrededor(*cen,half))
 G=np.vstack([clipped(viva(j)[0],*cen,half)for j in ids0])
 top=np.maximum(alturas(*v.T),calc(G,v))
 for q,value in zip(spots,top):q[1]=float(value)
 return count,piedrasL(h,p,spots,G,i)
def UVrojo(l,k,p):
 faces=[f for f in l.faces if visual(f.texture.lower())]
 if not faces:return 0
 idx=np.unique([v.point_index for f in faces for v in f.vertices])
 q=points(l)[idx][:,::2]+p[::2]
 a,b=uv(k,q,True)
 m=dict(zip(idx,zip(a.tolist(),b.tolist())))
 for f in faces:
  f.material=arena.replace('/','\\')
  for v in f.vertices:
   u0,u1=m[v.point_index];v.uv=tuple(u0);v.uv_sets[1]=tuple(u1)
 return len(faces)
def fuente(i,k,archivo):
 p=real(i)[-1];g,w,t,u=prev(i);q=aporte(i)
 rec=detalle_base(i,k,q,arena)
 if i in reusa:
  assert not len(g) and not len(t)
  old=odol(i)
  assert len(old.lods)==4 and old.lods[0].textures==[pooltex] and [m.material_name for m in old.lods[0].materials]==[poolmat]
  m=blank(pond=True)
  h,mg,mem,rd=m.lods
  h.properties.update(old.lods[0].named_properties)
  rec.update(estanque=True,centro_original=xyz(old.model_info.bounding_center).tolist(),compensa_origen=True)
  tria(h,w,p,pooltex,poolmat,16.)
  tria(rd,u,p,rw)
 else:
  b=archivo.read('mlod/'+model(i))
  assert len(b)==assets[str(i)]['tamano'] and code(b)==assets[str(i)]['mlod']==catR['modelos'][str(i)]['fuente']
  m=py.P3D(io.BytesIO(b));del b
  h,mg,mem,rd=m.lods
  assert np.max(abs(xyz(odol(i).model_info.bounding_center)))==0.
  rec.update(fuenteR=assets[str(i)]['mlod'])
 # Las piezas próximas al rápido y al puente retienen su propio material anterior.
 assigned=0 if k in ('ZB','MGAS') else UVrojo(h,k,p)
 patch(h,q,p,k);volumen(mg,q,p,maxdepth=2.1)
 tria(rd,q,p,rm)
 rec.update(asignados=assigned+len(q))
 count,det=ramal(i,k,h,p,q)
 rec.update(hierba=count,cantos=det,anteriores=assigned)
 vertices(h,[points(mg).min(0),points(mg).max(0),points(rd).min(0),points(rd).max(0)])
 rec['centro']=setbounds(h,np.zeros(3)).tolist()
 if i in reusa:couple(m)
 graba_plan(out,i,viva(i))
 cerrar(i,m,out,rec)
def fabricar():
 cambios()
 if not(out/'project'/arena).exists():material(out)
 with zipfile.ZipFile(Pub/'Riberas51-R.zip')as archivo:
  for i0,p in assets.items():
   i=int(i0)
   if (out/f'reglas/{i}.json').exists():continue
   fuente(i,p['sector'],archivo);gc.collect()
 if not(out/'native.log').exists():native(out)
if __name__=='__main__':fabricar()
