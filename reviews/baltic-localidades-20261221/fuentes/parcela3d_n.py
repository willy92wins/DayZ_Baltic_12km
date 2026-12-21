"""Preparar las 14 maquetas de trabajo, sin importar objetos comerciales ni tocar el mapa.
A partir del atlas entregado, el reparto y las cotas leídas del mundo compilado.
"""
from pathlib import Path
import math,sys,hashlib,io,json,zipfile
import numpy as np
import shapely as sh
WRP='85adc5da7b00f5cea52c055453811e816e6771bdcb8722fab790daf13fb585ef'
REPARTO='dd44270aef24ef85f162bc7c3668de27634d1dedfecc6cb63d3dcefad5336c8f'
FUENTE='3004ee5cdefd9a4977167ef05dc946ca0cde61d6c44f8f6ec8f87aef6cb77eda'
COTAS='27019dae86ae3e3c5dc79f4f5cc72b5010e3c7b27fa9020cc5cf7d06e8ec8ef5'
def code(b):return hashlib.sha256(b).hexdigest()
def grabar(p,d):
 b=json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
 if not p.exists():
  with p.open('xb') as f:f.write(b)
 assert p.read_bytes()==b,p
def leer(path,pin):
 assert path.resolve()==path
 b=path.read_bytes()
 assert code(b)==pin,(path,pin)
 return b
def tablero(q,d,capas=True):
 """Recortar cada triángulo de la cuadrícula contra la proyección de los viales.
 Mantener el plano de origen también bajo calles y otras marcas de color.
 """
 a=d['suelo']
 n=a['ancho'];assert n==38 and len(q)==n*n
 r=np.array(d['eje']);o=np.array(a['inicio'])
 assert abs(np.linalg.det(r)-1)<1e-10
 h=np.array(q).reshape(n,n)
 def altura(pts):
  f=(pts@r-o)/6.
  i=np.clip(np.floor(f).astype(int),0,n-2);u,v=(f-i).T
  assert max(np.max(u),np.max(v))<1.00001 and min(np.min(u),np.min(v))>-.00001
  l,p=i.T
  return np.where(u+v<=1,(1-u-v)*h[p,l]+u*h[p,l+1]+v*h[p+1,l],
           (u+v-1)*h[p+1,l+1]+(1-u)*h[p+1,l]+(1-v)*h[p,l+1])
 # Los dos triángulos comparten la diagonal SE a NO. Los ejes de planta de Blender son X e Y.
 pts=np.stack(np.meshgrid(np.arange(n)*6.,np.arange(n)*6.),-1).reshape(-1,2)
 v=(pts+o)@r.T
 ids=np.arange(n*n).reshape(n,n)[:-1,:-1].ravel()
 f=(ids[:,None,None]+np.array([[0,1,n],[1,n+1,n]])).reshape(-1,3)
 assert np.max(abs(altura(v)-q))<.000001
 ref=sh.polygons(v[f])
 total=6*6*(n-1)**2
 assert abs(sh.area(ref).sum()-total)<1e-5
 pint={}
 if capas:
  for t,w,p in d['rutas']:
   k={'calles':'Calle','pasos':'Paso','tren':'Vía'}.get(t,'Calzada')
   if len(p)>=2:pint.setdefault(k,[]).append(sh.buffer(sh.LineString(p),w/2,quad_segs=5))
  for t,*anillos in d['fondo']:
   k='Agua' if t=='agua'else 'Plaza'
   a=sh.Polygon(anillos[0],anillos[1:])
   if not a.is_valid:a=sh.buffer(a,0)
   assert a.is_valid
   pint.setdefault(k,[]).append(a)
  # La máscara identifica la huella y el hueco reservado. No se altera la elevación.
  w,b,_=np.array(d['medidas'])/2
  if d['id']=='AL01':pint['Turquesa']=[sh.box(-.65,-b,.65,b)]
  pint['Solar']=[sh.box(-w,-b,w,b)]
  pint['Resguardo']=[sh.Polygon(d['borde'])]
 def repartir(restos,pol):
  u=sh.intersects(restos,pol)
  sal=sh.intersection(restos[u],pol)
  restos[u]=sh.difference(restos[u],pol)
  return sal
 lotes={}
 disp=ref.copy()
 for k in ('Turquesa','Solar','Resguardo','Vía','Calzada','Calle','Paso','Plaza','Agua'):
  if k not in pint:continue
  pol=sh.union_all(pint[k])
  seg=repartir(disp,pol)
  lotes[k]=seg
 lotes['Relieve']=disp
 comprobacion=0
 trozos=[];de=[]
 for k,s in lotes.items():
  trozos2=sh.get_parts(sh.constrained_delaunay_triangles(s))
  area=sh.area(trozos2)
  assert abs(sh.area(s).sum()-area.sum())<.005,(k,len(s))
  co=sh.get_coordinates(trozos2[area>2.e-8]).reshape(-1,4,2)[:,:3,:]
  comprobacion+=area[area>2.e-8].sum()
  if not len(co):continue
  trozos.append(co)
  de.extend([k]*len(co))
 assert abs(comprobacion-total)<.005
 co=np.concatenate(trozos)
 a,b,c=co.transpose(1,0,2)
 iz=((b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0])<0
 co[iz]=co[iz,::-1]
 xy,fn=np.unique(co.reshape(-1,2).round(7),return_inverse=True,axis=0)
 verts=np.column_stack([xy,altura(xy)]).astype('f4')
 verts,indices=np.unique(verts,return_inverse=True,axis=0)
 fa=indices[fn].reshape(-1,3)
 a,b,c=verts[fa].astype('f8').transpose(1,0,2)
 cruz=np.cross(b-a,c-a)
 valido=cruz[:,2]>1.e-8
 assert abs(cruz[valido,2].sum()/2-total)<.001
 err=np.max(abs(altura(((a+b+c)[valido]/3)[:,:2])-((a+b+c)[valido]/3)[:,2]))
 assert err<.000015,(d['id'],err)
 ff=fa[valido]
 assert len(ff)==len(np.unique(np.sort(ff,axis=1),axis=0))
 usados,ff=np.unique(ff,return_inverse=True)
 malla=dict(v=verts[usados].astype('f8').round(7).tolist(),f=ff.reshape(-1,3).tolist(),
            material=[de[i] for i in np.nonzero(valido)[0]],error=float(err))
 return malla,altura
def escena(z,ref,d,q):
 # Leer el OBJ entregado, y también las coordenadas del inventario de contactos.
 nombres=[p for p in z.namelist()if p.endswith('/'+ref+'.zip')]
 assert len(nombres)==1
 raw=z.read(nombres[0])
 with zipfile.ZipFile(io.BytesIO(raw))as g:
  k=json.loads(g.read(ref+'/Solar.json'))
  c=json.loads(g.read(ref+'/Cotas.json'))
  doc=g.read(ref+'/Encargo.md').decode('utf-8-sig')
  model=g.read(ref+'/Uniones/'+ref+'.obj')
 b=np.array([list(map(float,r.split()[1:]))for r in model.decode().splitlines()if r.startswith('v ')])
 tr=np.array([[int(v)-1 for v in r.split()[1:]]for r in model.decode().splitlines()if r.startswith('f ')])
 assert np.allclose(b,c['vertices'],atol=5.e-7,rtol=0)and np.array_equal(tr,c['caras'])
 assert k['ref']==c['id']==d['id']==ref
 assert np.max(abs(np.array(k['origen'])-d['puesto']))<.00001
 assert np.allclose([k['eje_este'],k['eje_fondo']],d['eje'],atol=1.e-10,rtol=0)
 terreno,altura=tablero(q,d)
 guia=b[:,[0,2,1]]
 caras=tr[:,[2,1,0]]
 a,v,g=guia[caras].transpose(1,0,2)
 nv=np.cross(v-a,g-a)
 assert (nv[:,2]>0).all()
 cambios=[]
 for p,u,pu in zip(k['soleras'],c['pasos'],d['puerta'],strict=True):
  assert abs(u['luz']-pu['luz'])<.00001
  x,h,y=u['origen']
  assert max(abs(p['centro'][i]-u['origen'][i])for i in range(3))<1.e-5
  assert abs(float(altura(np.array([[x,y]]))[0])-h)<.000003
  pasos=np.array([x,y])-np.array(u['hacia'])*np.linspace(0,6.35,40)[:,None]
  cambios.append(dict(nombre=u['nombre'],p=[x,y,h],luz=u['luz'],hacia=u['hacia'],largo=u['largo'],lateral=u['lateral'],
   externo=np.column_stack([pasos,altura(pasos)]).round(7).tolist(),alto=u['mayor']))
 assert len(cambios)==2
 i0=abs(guia[:,2]-altura(guia[:,:2]))
 assert i0.min()<.000003
 zona={k:d[k]for k in ('id','nombre','titulo','puesto','eje','angulo','medidas','borde','giro','plantas','vecinos','mas_proximo')}
 return dict(mundo=WRP,kit=code(raw),obj=code(model),referencia=zona,terreno=terreno,contactos=cambios,
             union={'v':guia.tolist(),'f':caras.tolist()},encargo=doc)
def preparar(root,arch,out,solo):
 c=(root/'Entornos.html').read_text('utf-8')
 assert code(c.split('const data=')[1].split(';\nconst $=')[0].encode())==FUENTE
 d=json.loads(c.split('const data=')[1].split(';\nconst $=')[0]);assert d['mundo']==WRP
 q=json.loads(leer(root/'medicion.json',COTAS))
 assert q['base']==d['base'] and set(q['alturas'])==set(d['zonas']) and len(d['zonas'])==14
 out.mkdir(exist_ok=True)
 with zipfile.ZipFile(io.BytesIO(leer(arch,REPARTO)))as z:
  for ref in (solo or list(d['zonas'])):
   a=escena(z,ref,d['zonas'][ref],q['alturas'][ref])
   grabar(out/(ref+'.json'),a)
   print(ref,len(a['terreno']['f']),len(a['union']['f']),'máx.',round(a['terreno']['error']*1.e6,3),'micras',flush=True)
if __name__=='__main__':preparar(*(Path(p).resolve()for p in sys.argv[1:4]),sys.argv[4:])
