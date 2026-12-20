from union import *
from reunir import *
from scipy.interpolate import interp1d
cases={16824012:16831530,zt:16830688}
def surface(i):
 # Marco local tomado del extremo real del arroyo nativo.
 native=cases[i]
 g=only('vista',native)
 high=g[:,:,1].max()
 a,d,n=max([(w,d,n) for w,d,n in lips(native)if np.ptp(w[:,1])<.001 and np.linalg.norm(w[1]-w[0])<8 and abs(w[:,1].max()-high)<.002],key=lambda t:t[0][:,2].mean()*(1 if i!=zt else -1))
 mid=a[:,::2].mean(0)
 # En el Tigoda se recoge todo el abanico del lado derecho. En Zhelcha
 # el empalme cae sobre el arroyo oblicuo y se desvanece dentro de él.
 if i!=zt:
  us=np.linspace(-.9,5.28,64);vs=np.linspace(-.19,2.38,29)
 else:
  us=np.linspace(-4.52,1.34,66);vs=np.linspace(-.18,1.28,24)
 u,s=np.meshgrid(us,vs)
 xy=mid+u[:,:,None]*d+s[:,:,None]*n
 pos=xy.reshape(-1,2)
 native_y=lamina(g,(mid+u[:,:,None]*d-.019*n).reshape(-1,2)).reshape(u.shape)
 assert np.min(native_y)>0
 x,z=mid
 rest=db['vista'][db['vistaid']!=native];rest=rest[close(rest,x,z,12)]
 base=lamina(rest,pos).reshape(u.shape)
 fl=floor(pos).reshape(u.shape)
 if i==zt:
  b=np.where(base>0,base,3.151)
  span=.79+.123*np.cos(2.46*u)+.145*np.sin(1.37*u-.18)
  low=b-.032
  # Dentro de la curva apenas hay solape. Reducir la salida en el límite de la lámina contigua.
  k=ndi.distance_transform_edt(base>0)
  alpha=fade((k-.02)/2.15)
  low=np.where(k>0,low,b-.12)
 else:
  low=np.where(base>0,base-.027,1.402)
  span=1.69+.38*np.sin(u*1.54-.37)+.15*np.cos(u*3.47+.22)
  alpha=1
 crest=native_y+.0038-.006*fade((-s-.005)/.129)
 front=fade((s+.005)/span)
 h=crest+(low-crest)*front
 if i==zt:
  h=h-(1-alpha)*.159*fade((s+.006)/.225)
 # Retirar la lámina bajo el nativo aguas arriba, bajo la tierra en el
 # exterior y bajo el nuevo curso en la última fila.
 h-=.062*fade((-s-.042)/.14)
 h-=.12*fade((us[0]+.73-u)/.71)+.12*fade((u-us[-1]+.65)/.63)
 if i!=zt:
  h=np.maximum(h,1.308)
 else:h=np.maximum(h,2.895)
 t=gridtri(xy[:,:,0],xy[:,:,1],h)
 # UV en la misma orientación y escala que las del modelo de flujo que sale del tramo nativo.
 p=obj(native).lods[0].proxies[0];k=p.model.replace(chr(92),'/').lower().strip('/')+'.p3d'
 child=od.ODOL.from_bytes(data(k),strict=True);l=child.lods[0]
 tr=p.transformation;r=tr.orientation
 frame=np.stack([xyz(r.aside),xyz(r.up),xyz(r.dir)])
 vv=(np.array([xyz(q)for q in l.vertices])+xyz(child.model_info.bounding_center))@frame+xyz(tr.position)
 vv=vv@pose(native)[:3]+pose(native)[3]
 uv=np.array(l.uv_sets[0].uv_data).reshape(-1,2)
 vx=(vv[:,::2]-mid)@d;sx=(vv[:,::2]-mid)@n
 ax=np.argsort(vx);vt=vx[ax][::2]
 assert abs(np.diff(np.sort(vx).reshape(-1,2),axis=1)).max()<.001
 unique=np.unique(t.reshape(-1,3),axis=0)
 val=(unique[:,::2]-mid)@d;zz=(unique[:,::2]-mid)@n
 uvlist=[]
 for end in [0,1]:
  ids=ax.reshape(-1,2)
  take=ids[np.arange(len(ids)),np.argsort(sx[ids],axis=1)[:,end]]
  uvlist.append(interp1d(vx[take],uv[take],axis=0,fill_value='extrapolate')(val))
 uvmap=uvlist[1]+(uvlist[1]-uvlist[0])*(zz/np.ptp(sx))[:,None]
 assert l.textures==[st31.WATER_TEX] and np.ptp(uvmap,axis=0).max()<.31
 return t,uvmap
def generate(root):
 types=root/'project/tramos';types.mkdir(parents=True,exist_ok=False)
 base=P/'caja03';rows=read(base/'datos.json')
 for i in cases:
  f=base/'project/tramos'/Path(model(i)).name
  assert sha(f)==rows[str(i)]['mlod']
  m=py.P3D(io.BytesIO(f.read_bytes()));h=m.lods[0]
  t,uv=surface(i)
  ctr=xyz(obj(i).model_info.bounding_center)
  off=pose(i)[3]-ctr
  agregar(h,off,t,st31.WATER_TEX,st31.WATER_MAT,uv=uv)
  dg=setbounds(h,ctr);assert np.max(abs(dg))==0
  with (types/f.name).open('xb') as fp:m.write(fp)
  rows[str(i)].update(mlod=sha(types/f.name),caras=len(h.faces),vertices=len(h.points),vertedero=len(t),adyacente=cases[i])
 save(root/'datos.json',rows)
 compile_models(root)
 for src0 in (base/'native/output').glob('*.p3d'):
  if src0.name not in [Path(model(i)).name for i in cases]:
   shutil.copyfile(src0,root/'native/output'/src0.name)
def inspect_sheet(i,d):
 base=P/'caja03';n=Path(model(i)).name
 prev=(base/'native/output'/n).read_bytes();prior=read(base/'inspeccion.json')[str(i)]
 assert prior['despues']==code(prev)
 a,b=[od.ODOL.from_bytes(x,strict=True)for x in (prev,d)]
 assert not b.lod_errors and np.array_equal(xyz(a.model_info.bounding_center),xyz(b.model_info.bounding_center))
 ba,bb=lodblocks(prev,a),lodblocks(d,b)
 assert ba[1:]==bb[1:],(i,[b==a for b,a in zip(ba,bb)])
 o,q=[materialize(m,pose(i),model(i)) for m in (a,b)]
 for k in ['gravaV','grava','agua']:assert np.array_equal(o[k],q[k]),(i,k)
 u=o['vista'];v=q['vista']
 known={tuple(k.ravel()) for k in u};latest={tuple(k.ravel())for k in v}
 assert known<=latest
 new=np.array([j for j in v if tuple(j.ravel())not in known])
 t,uv=surface(i);assert len(new)==len(t)
 assert np.max(cKDTree(new.reshape(-1,3)).query(t.reshape(-1,3))[0])<.00001
 # Comprobación ortogonal al borde compilado, ambos lados a 1 cm de la junta.
 native=cases[i];baseworld=db['vista'][db['vistaid']!=i]
 x,z=(1427,1140.7)if i==zt else(11296.2,6588.3)
 old=np.vstack([u,baseworld[close(baseworld,x,z,8)]])
 wet=localT('gravaV',x,z,8)
 after=np.vstack([old,new]);samples=[]
 for w,di,nn in lips(native):
  pts=np.linspace(*w[:,::2],96)
  l,r=pts-.01*nn,pts+.01*nn
  hl=lamina(old,l);hr=lamina(old,r)
  bottom=np.maximum(floor(pts),lamina(wet,pts))
  active=(np.minimum(hl,hr)>bottom+.005)&(hl-hr>.034)
  if not np.any(active):continue
  final=lamina(after,l)-lamina(after,r)
  samples.extend(zip((hl-hr)[active],abs(final[active])))
 m0,m1=np.max(samples,axis=0)
 print('labio',i,len(samples),m0,m1,flush=True)
 assert m1<.014,(i,m0,m1)
 prior.update(despues=code(d),agua=len(v),caras=len(b.lods[0].faces),huella_agua_identica=False,vertedero=dict(nativo=native,caras=len(new),muestras=len(samples),antes=float(m0),despues=float(m1),separacion_m=.02))
 return prior
def main(root):
 if not root.exists():generate(root)
 for i in cases:inspect_sheet(i,(root/'native/output'/Path(model(i)).name).read_bytes())
if __name__=='__main__':main(P/sys.argv[1])
