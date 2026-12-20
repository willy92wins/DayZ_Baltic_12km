from aporte import *
from entrega import espacio,medida
import subprocess as sp,_winapi,ast
def reusar(src,pin,lista):
 f=F/src;assert sha(f)==pin
 modulo=ast.parse(f.read_bytes(),filename=str(f))
 funciones=[r for r in modulo.body if isinstance(r,ast.FunctionDef)and r.name in lista]
 assert len(funciones)==len(lista)
 exec(compile(ast.Module(body=funciones,type_ignores=[]),str(f),'exec'),globals())
reusar('secciones.py','7c05987946ae4f45a802b1bfc7a3d72923b759fa8360e0bb55b3781737305c91',['native'])
reusar('artesano.py','30c4f71bbb8dea163a7779665d4bb7474e7084d5305662c1addd2b6c05ff30ba',['vertices','face3'])
assert sha(F/'trias.py')=='741ba3db588e947dab8f7affb0728a4b241c1ed9437a39ba5e05a17246cbdec4'
cresta=r'dz\plants\clutter\data\c_concretegrass_bunch_ca.paa'
oscura=r'dz\plants\clutter\data\c_elytrigia_green_ca.paa'
seca=r'dz\plants_bliss\clutter\data\c_grassdry_ca.paa'
espiga=r'dz\plants_bliss\clutter\data\c_anthoxanthum_ca.paa'
grupos={
 'Codo':[(1407.19,1113.49,.62,1.08,14),(1407.67,1114.59,.66,.55,8),(1406.58,1115.7,.58,1.11,9)],
 'Union':[(1430.23,1149.44,.5,1.35,12),(1430.58,1150.78,.57,.79,9),(1429.88,1147.02,.52,.76,8)],
 'Lado':[(1425.71,1150.03,.68,1.09,12)],
 'Entrante':[(5873.72,1236.65,.85,.39,11),(5874.13,1237.8,.47,.77,7),(5872.8,1237.18,.73,.47,5)],
 'Playa':[(5968.77,4490.84,1.46,.57,9),(5971.7,4490.28,1.88,.55,16),(5975.45,4489.66,1.76,.66,15),(5976.8,4488.86,.83,.57,6)]}
bajas={16817686:(1431.34,1155.89,1.44,.94),16831520:(11270.31,6550.02,1.88,.97)}
def rebajar(i,h,p):
 if i not in bajas:return 0
 x,z,u,v=bajas[i]
 coords=points(h)+p
 plantas={w.point_index for s in h.faces if 'c_grassdry'in s.texture for w in s.vertices}
 assert not plantas.intersection(w.point_index for s in h.faces if 'c_grassdry'not in s.texture for w in s.vertices)
 # Los abanicos originales se escriben en grupos de cuatro caras y cuatro puntos.
 fs=[s for s in h.faces if 'c_grassdry'in s.texture]
 assert len(fs)%4==0
 done=0
 for j in range(0,len(fs),4):
  indices=sorted({w.point_index for s in fs[j:j+4]for w in s.vertices})
  assert len(indices)==4
  b0=coords[indices[:2]].mean(0)
  r=np.hypot((b0[0]-x)/u,(b0[2]-z)/v)
  if r>1.:continue
  t=fade((1-r)/.41)
  for n in indices[2:]:
   q=coords[n].copy();q[1]=b0[1]+(q[1]-b0[1])*(1.-t*.45)
   h.points[n].coords=tuple(q-p)
  done+=1
 return done
def matas(n,h,p):
 i,tag,step,parts=parches[n]
 d=conjunto(n)
 rel=lambda k,xz:tomar(d,k,*xz.T)
 z=d['h'];st=d['st'];nor=ndi.gaussian_filter(z,.075/st)
 gz,gx=np.gradient(nor,st)
 rng=np.random.default_rng(55017+i+int(parts[0][0]*31))
 rads=[]
 for x,y,a,b,num in grupos[n]:
  count=0
  for _ in range(num*14):
   if count==num:break
   c=rng.uniform(-np.pi,np.pi)
   u=np.sqrt(rng.random())
   pt=np.array([[x+np.cos(c)*u*a,y+np.sin(c)*u*b]])
   if min([np.linalg.norm(pt[0]-e[:2])for e in rads]or [100.])<.186:continue
   if rel('rocks',pt)[0]>rel('h',pt)[0]-.034:continue
   r=rng.uniform(.14,.318)
   if n=='Entrante':r*=.83
   d0=rel('dist',pt)[0]
   if d0<r*.96+.14:continue
   pos=np.array([pt[0,0],rel('h',pt)[0],pt[0,1]])
   coef=np.array([rel(gx,pt)[0],-rel(gz,pt)[0]])
   if np.linalg.norm(coef)>.56:continue
   rads.append([*pt[0],r,*coef,d0,pos[1]]);count+=1
 before=len(h.points);root_min=9.;root_max=-99.
 for x,z,r,dx,dz,dist,y in rads:
  orient=rng.uniform(-np.pi,np.pi)
  for j in range(3):
   a=orient+np.pi*j/3.+rng.uniform(-.234,.234)
   side=np.array([np.cos(a),0,np.sin(a)])
   ortho=np.cross([0,1,0],side)
   tex=rng.choice([cresta,oscura,espiga,seca],p=[.44,.28,.16,.12])
   low=.997 if tex in (cresta,espiga)else .395
   uv=[(.002,low),(.998,low),(.002,.002),(.998,.002)]
   off=side*r*rng.uniform(.55,.83)
   off[1]=np.dot([dx,dz],off[::2])
   base=np.array([x,y-.085,z])
   tip=base+np.array([0,(r+.087)*rng.uniform(.91,1.28),0])+ortho*r*rng.uniform(-.21,.21)
   q=np.array([base-off*.7,base+off*.7,tip-off,tip+off])
   bottom=rel('h',q[:2,::2]);q[:2,1]=np.minimum(q[:2,1],bottom-.036)
   root_min=min(root_min,float(rel('dist',q[:,::2]).min()))
   root_max=max(root_max,float((q[:2,1]-bottom).max()))
   start=vertices(h,q-p)
   for tri in [(0,1,2),(1,3,2)]:
    for sgn in (-1,1):
     normal=sgn*.635*ortho+[0,-.772512,0]
     face3(h,start,tri if sgn==1 else tri[::-1],tuple(normal),str(tex),uv)
 assert root_min>.04 and root_max<-.034 and len(h.points)==before+12*len(rads)
 return dict(grupos=len(rads),margen_seco=root_min,raiz_maxima=root_max,centros=rads)
def realiza(i,root=XROOT,detalle_vegetal=None):
 assert i in focos or i in bajas
 f='mlod/'+model(i);dst=root/'project/tramos'/Path(f).name
 with zipfile.ZipFile(archive)as z:
  with z.open(f)as s:
   head=s.read(12);a=py.LOD(s);inicio=s.tell()
   assert head==b'MLOD'+struct.pack('<2I',257,4) and len(a.selections)==0
   raw=io.BytesIO();a.write(raw);assert inicio==raw.tell()+12
   assert z.open(f).read(inicio)==head+raw.getvalue()
   prev=points(a);assert np.array_equal(pose(i)[:3],np.eye(3))
   lo,hi=prev.min(0),prev.max(0);p=pose(i)[3]
   cuenta=len(a.faces)
   cortes=rebajar(i,a,p)
   sec={}
   for n in focos.get(i,[]):
    sec[n]=pincel(a,p,n)
    sec[n].update(matas(n,a,p))
   detalles=detalle_vegetal(i,a,p) if detalle_vegetal else None
   new=points(a)
   assert np.array_equal(lo,new.min(0))and np.array_equal(hi,new.max(0)),(i,lo,hi,new.min(0),new.max(0))
   assert len(a.points)<32550 and len(a.facenormals)<32550 and len(a.faces)<65000
   tail=hashlib.sha256();basehash=hashlib.sha256(head+raw.getvalue())
   dt=io.BytesIO();a.write(dt)
   assert py.LOD(io.BytesIO(dt.getvalue())).resolution==a.resolution
   dst.parent.mkdir(exist_ok=True,parents=True)
   before=dst.exists()
   with dst.open('rb'if before else 'xb')as output:
    def keep(b):
     if before:assert output.read(len(b))==b
     else:assert output.write(b)==len(b)
    keep(head);keep(dt.getvalue())
    while chunk:=s.read(4<<20):
     tail.update(chunk);basehash.update(chunk);keep(chunk)
    if before:assert not output.read(1)
   assert hcat[i]['fuente']==basehash.hexdigest()
   record=dict(id=i,modelo=model(i),conservado=tail.hexdigest(),lods_intactos=3,original=hcat[i]['fuente'],mlod=sha(dst),antes=hcat[i]['despues'],caras_pre=cuenta,caras=len(a.faces),puntos=len(a.points),hierba_corta=cortes,marcas=sec,caja_igual=True)
   if detalles:record['detalles']=detalles
   save(root/f'reglas/{i}.json',record)
   print(i,cuenta,len(a.faces),cortes,[(n,v['grupos'],round(v['margen_seco'],3))for n,v in sec.items()],flush=True)
def construye(root=XROOT):
 espacio(620<<20);assert sha(archive)==A['edicion']
 for name in [mask,mat,mat.replace('.rvmat','_arena.rvmat'),mat.replace('.rvmat','_ribera.rvmat')]:
  put(root/'project'/name,(root/'v3/proyecto'/mask).read_bytes() if name==mask else data(name))
 for i in sorted(set(focos)|set(bajas)):
  if not (root/f'reglas/{i}.json').exists():realiza(i,root);gc.collect()
 print('espacio',round(medida()/2**30,3))
if __name__=='__main__':
 if 'bin' in sys.argv:native(XROOT)
 else:construye()
