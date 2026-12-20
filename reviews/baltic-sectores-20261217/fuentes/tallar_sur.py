from cromia_sur import *
import pasos_madera as pm
from pasarelas import coords
flow=r'dz\water\streams\data\streams_flowmap_ca.paa'
agua_mat=r'dz\water\streams\data\water_streambed.rvmat'
contacto_agua=r'dz\surfaces\data\roadway\water_ext.paa'
def material(o):
 return (world+'/streams/data/'+tinte(o)+'.rvmat').replace('/','\\')
def entablado(o,m,org):
 assert np.array_equal(o.org,org)
 raw=(D/'via2/project/rail'/o.n).read_bytes()
 assert code(raw)==o.obra['mlod']
 ml=ff.py.P3D(io.BytesIO(raw))
 pm.fabricar(m,org,param[o.k])
 # Mantener exactamente la veta ya vista en el cliente, que depende de los índices originales.
 vis=m.lods[0];origen=ml.lods[0]
 madera=[f for f in origen.faces if f.texture not in (flow,ff.GRAVEL)]
 assert len(madera)==len(vis.faces)>1000
 for a,b in zip(vis.faces,madera):
  assert len(a.vertices)==len(b.vertices)
  a.texture=b.texture;a.material=b.material
  for u,v in zip(a.vertices,b.vertices):
   assert np.array_equal(np.float32(vis.points[u.point_index].coords),np.float32(origen.points[v.point_index].coords))
   u.uv=v.uv
 return dict(pasarela=o.k,anterior_visual=o.obra['anterior_visual'],mlod_anterior=o.obra['mlod'],via2=o.obra['actual'],preservadas=len(madera))
def catalogo(o):
 idx=np.flatnonzero(np.isin(ob['ids'],o.ids))
 assert len(idx)==len(o.ids)==len(np.flatnonzero(np.isin(ob['model'],ob['model'][idx])))==len(np.unique(ob['model'][idx]))
 assert np.all(ob['matrix'][idx,:9].reshape(-1,3,3)==np.eye(3))
 detalle={int(ob['ids'][i]):(ns[ob['model'][i]],ob['matrix'][i,9:].astype(float))for i in idx}
 return [detalle[k] for k in o.ids]
def superficie_global(t):
 p,ix=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
 ix=ix.reshape(-1,3)
 nor=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 nor/=np.linalg.norm(nor,axis=1)[:,None]
 nor[nor[:,1]>0]*=-1.
 vote=np.zeros_like(p)
 for d in range(3):np.add.at(vote,ix[:,d],nor)
 vote/=np.linalg.norm(vote,axis=1)[:,None]
 assert np.all(vote[:,1]<0.)
 return p,ix,vote
def uv_agua(o,s):
 if hasattr(o,'origen_uv'):
  lados=[-.000035,.999943];a,b=o.origen_uv,o.fin_uv
 elif o.k==s13:
  lados=[.99996,-.00002];a,b=-5.49689,-1.74692
 else:
  lados=[-.00002,.99995];a,b=-9.25237,-12.81471
 return np.stack((np.tile(lados,len(s)),np.repeat(a+(b-a)*s/o.L,2)),1)
def fisica(t,r):
 # No generar volúmenes de colisión inaccesibles. Un triángulo enteramente bajo un plano de tierra es invisible en toda su extensión.
 q=r[:,:,::2].reshape(-1,2)
 nod,b=tabla_nodo(q)
 parte=(nod[:,0]*2+(b[:,3]>0.)).reshape(-1,3)
 plano=(parte==parte[:,:1]).all(1)
 dh=r[:,:,1]-suelo(q,t).reshape(-1,3)
 ent=plano&(dh.max(1)<-.045)
 dep=np.maximum(.327,dh.max(1)+.153)
 assert max(dep)<2.13
 return ~ent,dep
def modelo(root,o,t,v,a,r):
 py=ff.py;add_mesh,add_prism=ensamble()
 s,w,c,vis,hid=agua_linea(o)
 assert np.array_equal(vis,v) and np.array_equal(hid,a)
 agua=superficie_global(v);tacto=superficie_global(a);grava=superficie_global(r)
 uv=uv_agua(o,s)
 assert len(agua[0])==len(uv) and len(tacto[0])==len(uv)
 uvs=[uv[cKDTree(raw.reshape(-1,3)).query(su[0])[1]]for raw,su in [(w,agua),(c,tacto)]]
 def tramo(q):return np.searchsorted(o.sta[1:],q,side='right').clip(max=len(o.ids)-1)
 iv=tramo(np.tile(.5*(s[1:]+s[:-1]),2))
 ir=tramo(o.localizar(r.mean(1)[:,::2])[0])
 body,dep=fisica(t,r)
 tt=centro(o)
 tex=read(root/'texturas.json')['archivos']
 for i,(ruta,org)in enumerate(catalogo(o)):
  n=Path(ruta).name
  assert n.endswith(str(o.ids[i])+'.p3d')
  m=py.P3D()
  for res in (1,1e13,1e15,3e15):
   lod=py.LOD();lod.resolution=res;lod.properties['autocenter']='0';m.lods.append(lod)
  vl,g,mem,rw=m.lods
  vl.properties.update(lodnoshadow='1')
  g.properties.update({'damage':'no','class':'house'})
  detalle=entablado(o,m,org) if n==o.n else {}
  def colocar(red,idx,l,tx,mt='',uv=None):
   vtx,caras,vnorm=red
   nod,ar=np.unique(caras[idx],return_inverse=True)
   p=vtx[nod];uv1=None
   if uv is None:
    uv0=(p[:,::2]-tt)/[4.8,-4.8]
    if mt:
     sc=getattr(o,'escala_uv',96.)
     uv1=(p[:,::2]-tt)/[sc,-sc]+.5
     assert uv1.min()>.025 and uv1.max()<.975
   else:uv0=uv[nod]
   k=len(l.facenormals)
   add_mesh(l,p-org,ar.reshape(-1,3),texture=tx,material=mt,upward_normal=l==rw,uv=uv0,uv1=uv1)
   assert len(l.facenormals)==k+len(nod)
   l.facenormals[k:]=list(map(tuple,vnorm[nod] if l==vl else -vnorm[nod]))
  j=iv==i;k=ir==i;ex=k&body
  assert np.any(j) and np.any(k) and np.any(ex)
  colocar(agua,j,vl,flow,agua_mat,uvs[0])
  colocar(tacto,j,rw,contacto_agua,uv=uvs[1])
  colocar(grava,k,vl,ff.GRAVEL,material(o))
  colocar(grava,k,rw,ff.BED)
  cnt=len(g.selections)
  assert cnt+ex.sum()<4094
  for zn,(f,d)in enumerate(zip(r[ex],dep[ex])):
   add_prism(g,f-org,cnt+zn+1,depth=d)
  assert len(g.selections)==cnt+int(ex.sum())
  bd=np.max(abs(np.array([p.coords for l in m.lods for p in l.points])),0)+.004
  for l in (vl,mem):
   for signs in [(-1,-1,-1),(-1,1,1),(1,1,-1),(1,-1,1)]:
    pt=py.Point();pt.coords=tuple(bd*signs);l.points.append(pt)
  buf=io.BytesIO();m.write(buf);f=put(root/'project/rail'/n,buf.getvalue())
  reg=dict(ruta=ruta,id=o.ids[i],origen=org,anterior=code(recurso(ruta)),mlod=sha(f),agua=int(j.sum()),grava=int(k.sum()),prismas=int(ex.sum()),grosor=max(dep[ex]),**detalle)
  yield n,reg
def producir(root,perfil=serie_paso):
 data={};tmp={}
 for k in (s13,s14):
  o,t,v,a,r=perfil(k,False)
  objetos=dict(modelo(root,o,t,v,a,r))
  assert len(objetos)==len(o.ids) and o.n in objetos
  print(k,len(objetos),'nuevos prismas',sum(x['prismas'] for x in objetos.values()),'suprimidos',sum(x['grava']-x['prismas']for x in objetos.values()),flush=True)
  data.update(objetos)
  tmp[k]=dict(largo=o.L,curva=o.raw[::16],antes=o.g0,agua=o.agua(o.arr[::16]),paso=o.mitad)
  if not (root/(k+'-fuente.npz')).exists():np.savez_compressed(root/(k+'-fuente.npz'),v=v,a=a,r=r,idx=np.flatnonzero(t!=tfin),z=t[t!=tfin])
 save(root/'fuentes.json',dict(compiler=binhash,objetos=data,recorridos=tmp))
 if not (root/'native.log').exists():compilador(root)
 assert all((root/'native/output'/n).exists() for n in data)
 print('Compilados',len(data))
if __name__=='__main__':producir(D/sys.argv[1])
