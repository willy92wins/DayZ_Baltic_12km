from editaN import *
from arcenesN import obra,parcelas
import gc
original=taller51.aluvion
basebuild=taller51.build
base_remap=taller51.remap
@lru_cache(2)
def conjunto(k):
 x,z,L=marcoN(k)
 n=min(1010,round(L/.109))
 d=scene(x,z,L,n,nueva,list(extra(x,z,L)))
 wet=(d['w']>d['h']+.008)|(d['u']>d['j']+.008)
 return d,edt(~wet)*d['step']
def herbazal(i,h,p,t,k):
 if len(t)==0 or len(h.points)>23450:return 0
 rng=np.random.default_rng(i+54654)
 ts=t[rng.integers(0,len(t),min(4500,max(320,len(t)*3)))]
 q=np.einsum('ij,ijk->ik',rng.dirichlet(np.ones(3),len(ts)),ts)
 x,y,z=q.T
 def at(a):return medio.eval2(d,a,x,z)
 scarce=.31*np.sin(x*.96+z*1.93)+.29*np.cos(x*1.3-z*.82)+.23*np.sin(2.31*x-1.6*z)+.17*np.sin(.47*x-.54*z)
 if k in nuevas:
  d=obra(k,round(parcelas[k][2]/.136))
  dist=at(d['d']);existing=at(d['top'])
  keep=(y>existing+.008)&(dist>1.17)&(at(d['slab'])<y-.03)&(at(d['water'].astype(float))<.01)&(scarce>.23)
  limit=min(138,max(18,round(len(t)*.052)))
 else:
  d,df=conjunto(k)
  dist=at(df)
  keep=(dist>.43)&(y>at(d['w'])+.059)&(abs(y-at(d['h']))<.043)&(dist<6.9)&(scarce>.163)
  if k=='TIGB':keep&=np.hypot((x-11456.)*.92,z-6827.1)<14.37
  if k=='ZHEL':keep&=np.hypot(x-1433.,z-1154.)<4.
  if k=='HORM':keep&=np.hypot(x-5638.1,z-5415.)<9.21
  if k=='VRUDA':keep&=np.hypot(x-5127.,z-5838.)<13.05
  if k=='SUYDA':keep&=(x>8435.4)|(x<8423.22)
  limit=94 if k in ('HORM','VRUDA','TIGB')else 39
 keep&=y>alturas(x,z)+.004
 use=np.flatnonzero(keep);rng.shuffle(use)
 chosen=[]
 sep=.266 if k not in nuevas else .398
 pts=np.empty((limit,2))
 for j in use:
  if len(chosen)==limit:break
  if len(chosen)and ((pts[:len(chosen)]-q[j,::2])**2).sum(1).min()<sep**2:continue
  pts[len(chosen)]=q[j,::2];chosen.append(q[j])
 return int(brotes(h,p,chosen,i+51795))
def aluv(i,h,ts,p):
 if orden[i]in ('ZHEL','HORM','VRUDA','SABA','SUYDA','TOS2'):
  return herbazal(i,h,p,ts,orden[i])
 return original(i,h,ts,p)
def arc(i,root):
 k=ext[i];p=pos(i);file=model(i);src=source(i)
 assert code(data(file))==hcat[i]['compiled']
 q=dict(id=i,modelo=file,antes=hcat[i]['compiled'],sector=k,fuenteJ=sha(src))
 m=py.P3D(io.BytesIO(src.read_bytes()))
 h,g,rd=m.lods
 assert len(m.lods)==3 and g.resolution>9e12 and rd.resolution>2.e15
 t=terrenoN(i)
 q['nuevos']=len(t)
 tria(h,t,p,stone,'',4.8);tria(rd,t,p,rm)
 indices=[int(k[9:])for k in g.selections if k.lower().startswith('component')]
 offset=max(indices,default=0)+1
 assert offset+len(t)<4094
 dep=np.maximum(.35,np.max(t[:,:,1]-alturas(t[:,:,0],t[:,:,2]),axis=1)+.14)
 if dep.max()>=4.25:
  posts=triangles(i,odol(i).lods[1],lambda t:True)
  assert i in (19398382,19398383)
  assert dep.max()<np.max(posts[:,:,1]-alturas(posts[:,:,0],posts[:,:,2]))
 for j,top in enumerate(t):add_prism(g,top-p,j+offset,depth=dep[j])
 q['hierba']=herbazal(i,h,p,t,k)
 vertices(h,[points(g).min(0),points(g).max(0)])
 delta=setbounds(h,xyz(odol(i).model_info.bounding_center))
 q['centro']=delta.tolist()
 q['asignados']=base_remap(i,h,p)
 if i==19399028:
  # Conservar el WRP incluso cuando Binarize desactiva el autocentrado de la pieza.
  centro=xyz(odol(i).model_info.bounding_center)
  for l in m.lods:
   l.properties['autocenter']='0'
   for pt in l.points:pt.coords=tuple(np.array(pt.coords)-centro)
  q['centro_local_compensado']=centro.tolist()
 assert q['asignados']>=len(t),(i,q['asignados'],len(t))
 assert all(len(l.points)<32550 and len(l.facenormals)<32550 and len(l.faces)<65000 for l in m.lods),i
 target=root/'project/tramos'/Path(file).name
 put(target,emit(m));q['mlod']=sha(target)
 return q
def crear(i,root):
 k=orden[i]
 taller51.capa=capaN if k in claras else capa
 try:
  if i in ext:return arc(i,root)
  if k not in ('TIGB','VRUDA')or len(terrenoN(i)):return basebuild(i,root)
  p=pos(i);file=model(i)
  assert code(data(file))==catalog[i]['sha']
  base=src51(i).read_bytes()
  q=dict(id=i,modelo=file,antes=catalog[i]['sha'],sector=k,fuenteJ=code(base))
  m=py.P3D(io.BytesIO(base));h=m.lods[0]
  q['hierba']=herbazal(i,h,p,nueva(i)[0],k)
  delta=setbounds(h,xyz(odol(i).model_info.bounding_center))
  q['centro']=delta.tolist()
  q['asignados']=base_remap(i,h,p)
  assert q['asignados']>0
  assert all(len(l.points)<32550 and len(l.facenormals)<32550 and len(l.faces)<65000 for l in m.lods),i
  target=root/'project/tramos'/Path(file).name
  put(target,emit(m));q['mlod']=sha(target)
  return q
 finally:taller51.capa=capa
def taller(ls):
 fijar()
 taller51.aluvion=aluv
 taller51.build=crear
 taller51.make(salida,ls)
 if all((salida/'reglas'/f'{i}.json').exists()for i in idsN):
  rows=read(D/'K2/fuentes.json')
  rows.update({str(i):read(salida/'reglas'/f'{i}.json') for i in idsN if i not in ext})
  save(salida/'fuentes.json',rows)
  save(salida/'taludes.json',{str(i):read(salida/'reglas'/f'{i}.json')for i in ext})
  if not (salida/'native.log').exists():native(salida)
if __name__=='__main__':taller(list(map(int,sys.argv[1:]))or idsN)
