from saba_forma import *
from extraer_rio import lector_modelos
import ast
def ensamble():
 ruta=J/'fuentes/trias.py'
 assert sha(ruta)=='741ba3db588e947dab8f7affb0728a4b241c1ed9437a39ba5e05a17246cbdec4'
 sc=dict(np=np,py3d=ff.py)
 nod=[m for m in ast.parse(ruta.read_text(encoding="utf-8")).body if isinstance(m,ast.FunctionDef)and m.name in ('add_mesh','add_prism')]
 exec(compile(ast.Module(nod,[]),str(ruta),'exec'),sc);return sc['add_mesh'],sc['add_prism']
def construir(t):
 py=ff.py;add_mesh,add_prism=ensamble()
 m=py.P3D()
 for res in (1,1e13,1e15,3e15):
  lod=py.LOD();lod.resolution=res;m.lods.append(lod)
 vis,g,mem,rw=m.lods
 vis.properties.update(lodnoshadow='1')
 g.properties.update({'damage':'no','class':'pond','autocenter':'0'})
 a,b=prim();e=superficie();r=grava(t)
 def anadir(l,trs,tex,mat='',s=4.8):
  pts,ix=np.unique(trs.reshape(-1,3)-org,axis=0,return_inverse=True)
  uv=pts[:,::2]/[s,s if s==16. else -s]
  add_mesh(l,pts,ix.reshape(-1,3),texture=tex,material=mat,upward_normal=l==rw,uv=uv)
 anadir(vis,np.vstack([a,e]),r'dz\data\data\normalmap1_dxt5.paa',r'dz\water\ponds\data\pond_moss_1.rvmat',16.)
 anadir(rw,np.vstack([b,e]),r'dz\surfaces\data\roadway\water_ext.paa','',16.)
 anadir(vis,r,ff.GRAVEL)
 anadir(rw,r,ff.BED)
 dh=r[:,:,1]-suelo(r[:,:,::2].reshape(-1,2),t).reshape(len(r),-1)
 dep=np.maximum(.36,dh.max(1)+.14);assert max(dep)<1.9 and len(r)<4093
 for j,(f,d)in enumerate(zip(r,dep)):add_prism(g,f-org,j+1,depth=d)
 bound=np.max(abs(np.vstack([r,e,a,b]).reshape(-1,3)-org),0);bound[1]+=max(dep)+.05
 for l in (vis,mem):
  for signs in [(-1,-1,-1),(-1,1,1),(1,1,-1),(1,-1,1)]:
   pt=py.Point();pt.coords=tuple(bound*signs);l.points.append(pt)
 return m,dict(ruta=nombre,id=oid,origen=org,anterior=sha0,agua_original=len(a),lamina=len(e),grava=len(r),grosor=max(dep),cota_fondo_max=dh.max())
def clave(t):return Counter(tuple(sorted(tuple(x)for x in q))for q in t.round(4))
def verificar(root,t,spec):
 n=Path(nombre).name;path=root/'native/output'/n
 data=path.read_bytes()
 md=od.ODOL.from_bytes(data,strict=True)
 assert not md.lod_errors and len(md.lods)==4
 cen=np.array(xyz(md.model_info.bounding_center));assert abs(cen).max()<.00003,cen
 out=lector_modelos()(md,ob['matrix'][uid].reshape(4,3).astype(float),nombre)
 a,b=prim();e=superficie();r=grava(t)
 for k,refer in zip(['vista','agua','gravaV','grava'],[np.vstack([a,e]),np.vstack([b,e]),r,r]):
  assert len(refer)==len(out[k]),(k,len(refer),len(out[k]))
  assert not (clave(refer)-clave(out[k])),(k,len(clave(refer)-clave(out[k])))
  assert k in ('grava','gravaV')or not (clave(a if k=='vista'else b)-clave(out[k]))
 print('ODOL',n,len(data),cen,[len(l.faces)for l in md.lods],flush=True)
 np.savez(root/'salida.npz',**out)
 spec.update(actual=code(data),caras=[len(l.faces)for l in md.lods])
 save(root/'obra.json',dict(compiler=binhash,objetos={n:spec}))
def preparar(root):
 t=molde();m,v=construir(t)
 types=root/'project/rail';types.mkdir(exist_ok=True,parents=True)
 p=types/Path(nombre).name;buf=io.BytesIO()
 m.write(buf);put(p,buf.getvalue());v.update(mlod=sha(p),relieve=code(t.tobytes()))
 np.save(root/'terreno.npy',t)
 if not (root/'native/output'/p.name).exists():compilador(root)
 verificar(root,t,v)
if __name__=='__main__':preparar(D/sys.argv[1])
