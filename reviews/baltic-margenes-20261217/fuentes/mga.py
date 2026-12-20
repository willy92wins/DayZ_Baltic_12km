from sectores import *
import shapely as sh
A1,A2=17370980,17371112
work=D/'W'
x0,z0=11133.,8727.
@lru_cache(40)
def pie(n):
 a=od.ODOL.from_bytes(data(n),strict=True)
 assert not a.lod_errors
 return xyz(a.model_info.bounding_center)
def planta(i):
 p=pose(i)
 return p[3]-pie(model(i))@p[:3]
def rodadura():
 shapes=[];paso=[]
 rows=tab[(abs(tab['matrix'][:,9]-x0)<118.)&(abs(tab['matrix'][:,11]-z0)<118.)]
 for r in rows:
  n=names[r['model']];i=int(r['ids'])
  if n.startswith(world+'/')and '/streams/' not in n:
   a=odol(i);p=pose(i)
   for j,l in enumerate(a.lods):
    road=abs(l.resolution-3e15)<1e9
    if not road and j:continue
    ix=np.array([(f.vertex_indices[0],x,y)for f in l.faces for x,y in pairwise(f.vertex_indices[1:])],dtype=int)
    if not len(ix):continue
    t=(np.array([xyz(q)for q in l.vertices])@p[:3]+p[3])[ix]
    polys=sh.polygons(t[:,:,::2])
    polys=polys[sh.area(polys)>1.e-7]
    if len(polys):(paso if road else shapes).append(sh.union_all(polys))
 fijas=[planta(int(r['ids']))[::2]for r in rows if names[r['model']].startswith('dz/plants')and int(r['ids'])not in (A1,A2)and np.linalg.norm(r['matrix'][9::2]-[x0,z0])<27.]
 return sh.union_all(paso),sh.union_all(shapes),cKDTree(fijas)
def follaje(i):
 l=odol(i).lods[0];p=pose(i);a=planta(i)
 local=np.array([xyz(q)for q in l.vertices])@p[:3]+p[3]-a
 def group(nombre):
  ix=np.unique([idx for s in l.sections if nombre in l.textures[s.texture_index].lower()for f in sel(l,s)for idx in f.vertex_indices])
  return local[ix]
 trunk,leaf=group('trunk'),group('leaves')
 return local,trunk,leaf
def ficha(i,root,d,lim):
 rd,obra,vec=lim
 a,trunk,leaf=follaje(i)
 base=planta(i);t=pose(i);p=t[3]+(root-base)
 p=p.astype('f').astype(float)
 r=p-pie(model(i))@t[:3]
 sample=lambda k,xz:tomar(d,k,*xz.T)
 xz=r[None,::2];line=base[None,::2]+np.linspace(0,1,160)[:,None]*(xz-base[::2])
 wet=float(np.min(sample('dist',line)))
 wood=trunk[trunk[:,1]<=.05]+r
 protrusion=wood[:,1]-sample('h',wood[:,::2])
 fr=leaf+r
 close=(sample('dist',fr[:,::2])<.075)&(fr[:,1]<sample('w',fr[:,::2])+.215)
 road=lambda pts:float(np.min(sh.distance(rd,sh.points(pts[:,::2]))))
 branch=a[a[:,1]<5.3]+r
 cell=np.floor(t[3,::2]/48.)
 assert (np.floor(xz/48.)==cell).all()and(np.floor(p[::2]/48.)==cell).all()
 ix=2047-np.rint(line[:,1]/6).astype(int),np.rint(line[:,0]/6).astype(int)
 with np.load(F/'limites.npz')as zona:
  assert not any(zona[k][ix].any()for k in ('humedal','isla','navegable','apoyos','tren'))
 return dict(id=i,modelo=model(i),ancla=p.tolist(),raiz=r.tolist(),misma_celda=cell.astype(int).tolist(),
  raices_al_aire_m=round(float(protrusion.max()),4),hojas_bajas_cauce=int(close.sum()),tierra_m=float(sample('terra',xz)[0]),
  apoyo_visible_m=float(sample('h',xz)[0]),apoyo_fisico_m=float(sample('road',xz)[0]),recorrido_tierra_min_m=wet,
  a_orilla_m=float(sample('dist',xz)[0]),distancia_plantas_m=float(vec.query(xz)[0][0]),
  distancia_pie_a_calzada_m=road(r[None,:]),distancia_ramas_bajas_a_calzada_m=road(branch),
  distancia_pie_a_obra_m=float(sh.distance(obra,sh.points(xz))[0]),base_cruda=t[3].tolist())
def mgc():
 assert sha(F/'limites.npz')=='192498488cec9139be0e3e316005ea4d76775768e9f9599038c1eed3de61c795'
 d=mesa(x0,z0,42.,1051)
 original={i:planta(i)for i in [A1,A2]}
 nueva={A1:original[A1]-[0.,.61,0.],A2:np.array([11135.55,2.286,8729.18])}
 lim=rodadura()
 result=[]
 for i in (A1,A2):
  b=ficha(i,original[i],d,lim)
  c=ficha(i,nueva[i],d,lim)
  print(i,'aire ramas antes',b['raices_al_aire_m'],b['hojas_bajas_cauce'],'ahora',c['raices_al_aire_m'],c['hojas_bajas_cauce'],'D paso, obra, rama, orilla, vecinos',*[round(c[k],2)for k in ('distancia_pie_a_calzada_m','distancia_pie_a_obra_m','distancia_ramas_bajas_a_calzada_m','a_orilla_m','distancia_plantas_m')],flush=True)
  result.append(dict(antes=b,final=c))
 for r in result:
  m=r['final']
  assert m['hojas_bajas_cauce']==0 and m['raices_al_aire_m']<.01 and m['recorrido_tierra_min_m']>.3
  assert m['distancia_ramas_bajas_a_calzada_m']>1.5 and m['distancia_pie_a_obra_m']>1.3 and m['distancia_plantas_m']>4.
  assert m['a_orilla_m']>1.4 and m['raiz'][1]<min(m['apoyo_visible_m'],m['apoyo_fisico_m'])
 assert np.linalg.norm(nueva[A1][::2]-nueva[A2][::2])>7.
 return result
def escribir(result):
 file=B/'baltic_trial.wrp';tgt=work/'baltic_trial.wrp'
 assert sha(file)==A['mundo'];z=read(B/'objetos.json')
 patches={}
 for q in result:
  i=q['final']['id'];j,=np.nonzero(ids==i)[0]
  start=int(z['offset']+j*tab.dtype.itemsize+tab.dtype.fields['matrix'][1]+9*4)
  patches[start]=struct.pack('<3f',*q['final']['ancla'])
  q['byte']=start
 if not tgt.exists():
  tgt.parent.mkdir(parents=True,exist_ok=True)
  with file.open('rb') as s,tgt.open('xb') as f:
   offset=0
   while b:=s.read(4<<20):
    for p,r in patches.items():
     if offset<=p<offset+len(b):
      assert p-offset+12<=len(b)
      b=b[:p-offset]+r+b[p-offset+12:]
    f.write(b);offset+=len(b)
 with tgt.open('rb')as f:
  raw=f.read(32<<20)
  assert vv.LARGE_MODEL_INVENTORIES.setdefault(len(names),z['pin'])==z['pin']
  idx,h,g=vv.world_sections(raw,tgt.stat().st_size)
  assert idx['names']==names and idx['offset']==z['offset'] and np.array_equal(idx['heights'],ground)and idx['count']==len(tab)
  now=np.memmap(tgt,dtype=vv.DTYPE,mode='r',offset=idx['offset'],shape=(len(tab),))
  assert np.array_equal(tab['matrix'][:,:9],now['matrix'][:,:9])and set(map(int,ids[np.any(now['matrix'][:,9:]!=tab['matrix'][:,9:],axis=1)]))=={A1,A2}
  for q in result:
   j,=np.nonzero(ids==q['final']['id'])[0]
   assert np.array_equal(now[j]['matrix'][9:],q['final']['ancla'])
 with file.open('rb')as a,tgt.open('rb')as b:
  for p,y in sorted(patches.items()):
   while (l:=p-a.tell())>0:
    n=min(l,1<<22);assert a.read(n)==b.read(n)
   assert a.read(12)!=y and b.read(12)==y
  while data0:=a.read(4<<20):assert b.read(len(data0))==data0
  assert not b.read(1)
 obj=dict(base=sha(file),actual=sha(tgt),ajustes=result,objetos=len(tab),resto_identico=True)
 save(work/'asiento.json',obj)
 print('WRP',obj['actual'],len(result),'anclajes')
if __name__=='__main__':escribir(mgc())
