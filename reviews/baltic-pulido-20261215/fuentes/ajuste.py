from volante import *
import soportes
commune=list(range(19399025,19399037))
archive=R/'edicion/definitivos.zip'
def sides(h,p):
 # El material de la cara superior proyectaba una línea brillante en el canto
 # estrecho. En el plano vertical se usa la parte mate del mismo hormigón.
 v=points(h)+p;n=0
 for f in h.faces:
  if 'concrete_panel' not in f.texture:continue
  t=v[[a.point_index for a in f.vertices]]
  cr=np.cross(*(t[1:]-t[0]))
  if abs(cr[1])>1.e-8 or np.linalg.norm(cr)<1.e-8:continue
  f.material=''
  for j,pt in zip(f.vertices,t):
   j.uv=(j.uv[0],.55+(max(t[:,1])-pt[1])*.208)
  n+=1
 assert n
 return dict(cantos_mates=n)
def erosion(h,p,fg,i):
 # La escollera sólo se modifica en su coronación. El pie y el cauce se conservan.
 v=points(h)+p;idx=np.unique([q.point_index for f in fg for q in f.vertices])
 x,y,z=v[idx].T
 if i==bridge:
  bell=np.exp(-((x-8436.76)/.72)**2-((z-7555.29)/.582)**2)
  roll=fade((y-3.114)/.078)
  retreat=np.minimum(.087,bell*roll*.092)
  sel=retreat>.0001
  assert sel.sum()>0
  assert np.min(y[sel])>3.105
  for k,shift in zip(idx[sel],retreat[sel]):
   h.points[k].coords=tuple(v[k]-p+np.array([.094*shift,-.23*shift,shift]))
  aux=dict(retroceso_m=float(retreat.max()),altura_m=float(.23*retreat.max()),nodos=int(sel.sum()))
 else:aux={}
 alpha={}
 if i!=bridge:
  # Manchas de suelo en la terraza del 105. Dar continuidad a la zona de
  # transición de la ladera sin recolorear las gravas mojadas ni la lámina.
  from scipy.spatial import cKDTree
  w=localT('vista',11405,6773,29)
  a=np.array([(u/8,v0/8,1-u/8-v0/8)for u in range(9)for v0 in range(9-u)])
  d=cKDTree((a@w).reshape(-1,3)[:,::2]).query(v[idx,::2])[0]
  take=fade((d-.41)/1.62)*fade((y-1.77)/.13)
  take*=fade((6780-z)/3.35)*fade((11413-x)/2.61)*fade((z-6767.41)/2.58)
  take=np.maximum(take,fade((11414.-x)/3.44)*fade((x-11406.6)/1.19)*fade((6768.28-z)/1.53)*fade((d-.28)/1.46))
  mix=.84+.13*np.cos(.93*x-.62*z)
  tone=305+10*np.cos(x*1.35+z*.87)+21*np.sin(.36*z-.39*x)+8.7*np.sin(2.63*x+.57*z)
  alpha={int(k):(base0,noise)for k,base0,noise in zip(idx,take*mix,tone/1024)if base0>.001}
  for f in fg:
   for c in f.vertices:
    if c.point_index in alpha:
     a,b=alpha[c.point_index]
     u,w=c.uv_sets[1];c.uv_sets[1]=(u*(1-a)+b*a,w)
  aux['textura']=len(alpha)
 return aux
def rubble(h,p,i,ground):
 rng=np.random.default_rng(i+211)
 # Cantos en grupos irregulares junto al encuentro de la grava con el talud.
 if i==bridge:
  starts=[(8428.17,7562.19),(8430.60,7560.84),(8431.24,7560.43),(8433.16,7559.23),(8435.79,7556.99),(8436.8,7555.73),(8437.4,7556.04),(8441.,7556.32),(8434.48,7553.35),(8430.2,7557.65)]
 else:starts=[(11408.6,6766.37),(11410.21,6766.29),(11410.77,6766.36),(11408.1,6767.21),(11412.,6767.23),(11400.22,6772.57),(11399.34,6772.87),(11401.76,6772.57)]
 pts=[];vs=points(h)+p
 lo=vs.min(0);hi=vs.max(0)
 for centre in starts:
  for j in range(23 if i==bridge else 14):
   a,c=centre+rng.normal(size=2)*[.436,.327]
   size=rng.uniform(.193,.334) if j==0 else .199*rng.uniform(.26,1.08)
   if not (lo[0]+size<a<hi[0]-size and lo[2]+size<c<hi[2]-size):continue
   if any(np.linalg.norm(np.array([a,c])-other[:2])<.76*(size+other[2]) for other in pts):continue
   pts.append(np.array([a,c,size]))
 pts=np.array(pts);q=pts[:,:2]
 ang=rng.random(len(q))*6.28
 dist=np.linspace(0,2*np.pi,10,endpoint=False)[None,:]+ang[:,None]+rng.uniform(-.135,.135,size=(len(q),10))
 s=pts[:,2,None]*rng.uniform(.859,1.18,size=dist.shape)
 v=np.stack([s*np.cos(dist),s*np.sin(dist)*rng.uniform(.67,1.,size=(len(q),1))],axis=2)
 test=np.concatenate([q[:,None],q[:,None]+v*.62,q[:,None]+v],axis=1)
 d=test.reshape(-1,2)
 water=lamina(localT('vista',*p[::2],40),d).reshape(test.shape[:2])
 levels=np.maximum(floor(d),lamina(ground,d)).reshape(test.shape[:2])
 t=[];r=[];height=[]
 for j,((a,c,size),b) in enumerate(zip(pts,levels)):
  if b[0]<water[j,0]+.014 or b[0]>3.38 and i==bridge:continue
  if b[0]<(3.078 if i==bridge else 1.65)or np.ptp(b)>.367 or b[0]>hi[1]-.14:continue
  if np.any(b<water[j]-.017):continue
  if abs(np.median(b)-b[0])>.071:continue
  h0=min(rng.uniform(.37,.70)*size,.128)
  y=np.r_[b[0]+h0, .52*b[1:11]+.48*b[0]+h0*rng.uniform(.44,.86,10),b[11:]-rng.uniform(.037,.081,10)]
  mesh=np.column_stack([test[j,:,0],y,test[j,:,1]])
  if np.any(mesh<lo+.001)or np.any(mesh>hi-.001):continue
  faces=[]
  for k in range(10):
   u,w=1+k,1+(k+1)%10;faces.extend([[0,u,w],[u,10+u,w],[w,10+u,10+w]])
  [t,r][int(rng.integers(2))].append(mesh[faces]);height.append(h0)
 assets=obj(oid).lods[0]
 for m,g in enumerate([t,r]):
  if not g:continue
  pts,ix=np.unique(np.vstack(g).reshape(-1,3),axis=0,return_inverse=True)
  mat=assets.materials[6+m].material_name;tex=assets.textures[[4,1][m]]
  assert 'stone_tex' in tex and 'stone_tex' in mat
  st31.add_mesh(h,pts-p,ix.reshape(-1,3),tex,mat,uv=(pts[:,::2]-p[::2])/.92)
 return dict(cantos=len(t)+len(r),altura_maxima=max(height,default=0))
def generate(box,build=True):
 types=box/'project/tramos'
 if build:
  types.mkdir(parents=True,exist_ok=False)
  for n in [material,world+'/streams/data/grava13_mask.paa']:
   f=box/'project'/n;f.parent.mkdir(parents=True,exist_ok=True)
   raw=data(n);assert raw==(V/'proyecto04'/n).read_bytes()
   f.write_bytes(raw)
 out={}
 with ZipFile(archive)as z:
  for i in [*ids,*commune]:
   name=model(i);info=current[str(i)]
   raw=z.read('mlod/'+name);m=py.P3D(io.BytesIO(raw));h=m.lods[0]
   p=pose(i)[3]-xyz(obj(i).model_info.bounding_center)
   assert np.array_equal(pose(i)[:3],np.eye(3))
   v=points(h)+p;old=[v.min(0),v.max(0)]
   if i in commune:r=sides(h,p)
   else:
    fg=[f for f in h.faces if f.texture==bed and f.material==rvname]
    assert fg
    r=erosion(h,p,fg,i)
    g=totria(h,fg)+p
    if i==edge:
     t,r['pie']=apron(h,p,fg);g=np.vstack([g,t])
    if i in [bridge,edge]:r.update(rubble(h,p,i,g))
   v=points(h)+p;assert np.array_equal(old,[v.min(0),v.max(0)])
   buff=io.BytesIO();m.write(buff);payload=buff.getvalue();assert payload!=raw
   out[i]=dict(r,mlod=code(payload),antes=code(raw),modelo=Path(name).name)
   if build:(types/Path(name).name).write_bytes(payload)
   if i not in commune:print(i,r,flush=True)
 if build:
  save(box/'retoque.json',out);compile_models(box)
  for i in commune:
   f=box/'native/output'/out[i]['modelo']
   a=f.read_bytes();b=a.replace(soportes.oldtex,soportes.newtex);assert a!=b and len(a)==len(b)
   f.write_bytes(b)
 print(len(out),flush=True)
if __name__=='__main__':generate(P/sys.argv[1],len(sys.argv)==2)
