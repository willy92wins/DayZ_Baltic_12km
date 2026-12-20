from andenes import *
import subprocess as sp,_winapi
os.environ['BALTIC_W']=str(W);sys.path.insert(0,str(F))
cwd0=os.getcwd()
try:
 os.chdir(F)
 import forja as ff
finally:os.chdir(cwd0)
tablones=r'dz\structures\data\wood\wood_plank_old_co.paa'
rodar=r'dz\surfaces\data\roadway\wood_planks_ext.paa'
binhash='0888330b9884c1875515b0f8c753735e3e97e2d61721d972de24f6da2d9dc2f7'
def subir(q,y):return np.stack([q[...,0],y,q[...,1]],axis=-1)
def preparar(i,e,k,t,v,f,m,org):
 a,b,c,g,mem,walk=m.lods
 p=t+v*3.93
 ancho=1.09
 L={8:6.25,9:7.,10:9.5}[i]
 ini=rail[e['line']]['y'][k]+.055
 def huella(u,s):return p+f*u+v*s
 def y(u,s):
  y2=suelo(huella(L,s)[None,:])[0]+.034
  return ini+(y2-ini)*u/L
 def loc(u,s,dy=0):return subir(huella(u,s),y(u,s)+dy)-org
 def ancho2(u):return np.array([loc(u,-ancho),loc(u,ancho)])
 def cajon(izq,der,ini,fin,off):return np.array([loc(u,w,off)for u in (ini,fin)for w in (izq,der)])
 # Los tres tablados ocupan sólo el lado de salida, fuera del balasto. El ancho libre es de 2,04 m.
 vanos=int(np.ceil(L/1.76));stop=np.linspace(0,L,vanos+1)
 camino=np.array([ancho2(u) for u in np.linspace(0,L,2*vanos+1)])
 ff.surface(walk,camino,rodar,2.,road=True)
 ff.body(g,camino-ff.UP*.022,camino-ff.UP*.161,True)
 # Vigas y apoyos arrimados, con la testa enterrada en cada extremo.
 pies=[]
 for w in (-.81,.81):
  for u in np.linspace(.20,L-.40,vanos+1):
   q=cajon(w-.082,w+.082,u-.084,u+.084,-.139)
   z=suelo((q+org)[:,::2])-org[1]
   if np.max(q[:,1]-z)<-.05:continue
   down=q.copy();down[:,1]=z-.17
   for lod in (a,b,c):ff.prism(lod,q,.4,ff.TIES,bottom=down)
   pies.append((q+org,down+org))
  for j,k2 in pairwise(stop):
   for lod in (a,b):ff.prism(lod,cajon(w-.074,w+.074,j,k2,-.067),.135,ff.TIES)
 for l in (b,c):
  for x0,x1 in pairwise(stop):
   ff.prism(l,cajon(-ancho,ancho,x0,x1,0),.087 if l==b else .145,tablones)
 # La textura tiene la fibra a lo largo de X. Los extremos de cada tabla varían unos mm.
 n=round(L/.24)
 for j in range(n):
  off=.006*math.sin(81.4*j+i)
  st=j*L/n+(.0 if not j else .002)
  fin=(j+1)*L/n-(0. if j==n-1 else .002)
  q=cajon(-ancho+off,ancho+off,st,fin,0.)
  lo=q-.076*ff.UP
  v0=.828*((j*.618033+.2*i)%1.)
  u0=.03*(j%5)
  uv=np.array([[u0,v0],[u0+.83,v0],[u0,v0+.094],[u0+.83,v0+.094]])
  if j%3!=0:uv[:,0]=1.-uv[:,0]
  ff.block(a,np.vstack([q,lo]),ff.BOX,tablones,np.vstack([uv,uv+[.02,.04]]))
 for w in (-1.023,1.023):
  for x0,x1 in pairwise(stop):
   for lod in (a,b):
    ff.prism(lod,cajon(w-.044,w+.044,max(.05,x0),min(L-.18,x1),.042),.061,ff.TIES)
 # Ningún soporte queda suspendido ni se mete en el agua. La superficie a ras coincide con la cara superior del andén.
 assert len(pies)>0
 pt=np.vstack([s[1] for s in pies]);assert np.min(suelo(pt[:,::2])-pt[:,1])>.16 and np.min(pt[:,1])>1.05
 topo=camino+org
 a2=np.linspace(-ancho,ancho,61)
 fin=huella(L,a2[:,None])
 res=np.interp(a2,[-ancho,ancho],topo[-1,:,1])-suelo(fin)
 assert res.min()>=.002 and res.max()<.09,(e['name'],res.min(),res.max())
 crit=np.max(abs(topo[-1,:,1]-ini))/L
 assert crit<.11
 return dict(nombre=e['name'],inicio=p,fin=huella(L,0.),ancho=ancho*2,largo=L,tablas=n,pies=len(pies),pendiente=crit,rasante=topo,distancias=[res.min(),res.max()],apoyos=pies)
def compilador(root):
 project=root/'project';types=project/'rail';out=root/'native'
 assert project.resolve()==project and root.parent==D and project.is_dir()
 (out/'output').mkdir(parents=True,exist_ok=False)
 resources=out/'resources/rail';resources.mkdir(parents=True,exist_ok=True)
 cmd=ff.cc.directory_command(project,out,next(types.glob('*.p3d')));cmd[6]='-textures='+str(resources);cmd[-1]='*.p3d'
 assert sha(ff.cc.BINARIZE)==binhash
 links=[]
 try:
  for k in ('bin','Core','DZ'):
   t=(ff.P/k).resolve(strict=True);j=project/k
   assert not j.exists() and not j.is_junction()
   _winapi.CreateJunction(str(t),str(j));links.append((j,t));assert j.samefile(t)
  with (root/'native.log').open('xb')as log:
   proc=sp.run(ff.cc.raw_command(cmd),cwd=project,executable=cmd[0],stdin=sp.DEVNULL,stdout=log,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW,timeout=420)
   assert proc.returncode==0
 finally:
  for j,t in links:
   assert j.parent==project==project.resolve() and j.is_junction() and j.samefile(t) and j.name in ('bin','Core','DZ')
   os.rmdir(j)
 assert sorted(p.name for p in (out/'output').glob('*.p3d'))==sorted(p.name for p in types.glob('*.p3d'))
def coords(a):return [np.array([xyz(q)for q in l.vertices]).reshape(-1,3)for l in a.lods]
def pasarelas(root):
 assert (ff.P/tablones).exists() and (ff.P/rodar).exists()
 fuente=F/'via01/project'/world/'rail';obj=read(F/'via01/objetos.json')
 obras={}
 for i,e,k,s,t,v,f in estaciones():
  if s!=1 or i not in (8,9,10): continue
  meta,=[a for a in obj if a['line']==e['line']and a['start']<k<=a['end']]
  n=meta['name']+'.p3d';dr=world+'/rail/'+n
  mod=ns.index(dr);idx,=np.flatnonzero(ob['model']==mod);b=recurso(dr)
  org=np.array(meta['origin']);assert np.array_equal(ob['matrix'][idx,9:],org)and int(ob['ids'][idx])==meta['id']
  assert sha(F/'via01/native/output'/n)==code(b)and sha(fuente/n)==meta['sha']
  data=(fuente/n).read_bytes();m=ff.py.P3D(io.BytesIO(data));q=io.BytesIO();m.write(q);assert q.getvalue()==data
  a=preparar(i,e,k,t,v,f,m,org)
  q=io.BytesIO();m.write(q);path=put(root/'project/rail'/n,q.getvalue())
  obras[n]=dict(**a,origen=meta,anterior=code(b),mlod=sha(path),ruta=dr)
 if not (root/'native.log').exists():compilador(root)
 for n,r in obras.items():
  b=recurso(r['ruta']);q=(root/'native/output'/n).read_bytes()
  x,y=[od.ODOL.from_bytes(raw,strict=True)for raw in (b,q)]
  assert not x.lod_errors and not y.lod_errors
  antes=coords(x);hoy=coords(y)
  assert len(antes)==len(hoy)==6 and np.array_equal(xyz(y.model_info.bounding_center),np.zeros(3))
  falta=[float(np.max(cKDTree(b1).query(a1)[0]))for a1,b1 in zip(antes,hoy)]
  assert max(falta)<.00025,falta
  l=y.lods[-1];assert abs(l.resolution-3e15)<1e9 and rodar in [s.lower().replace('/','\\')for s in l.textures]
  vertices=hoy[-1]+r['origen']['origin'];tabla=Plano(vertices[caras(l)])
  eje=r['rasante']
  bordes=cKDTree(vertices).query(eje.reshape(-1,3))[0]
  assert max(bordes)<.00001
  st=np.linspace(.00002,.99998,101);w=np.linspace(.00005,.99995,17)
  p=eje[0]+st[:,None,None]*(eje[-1]-eje[0])
  suelo2=(p[:,:1]+(p[:,1:]-p[:,:1])*w[None,:,None]).reshape(-1,3)
  close=tabla.top(suelo2[:,::2]);error=np.abs(close-suelo2[:,1])
  assert error.max()<.007,(n,error.max())
  assert np.min(close-suelo(suelo2[:,::2]))>-.005
  r.update(actual=code(q),error_nodos_max=max(bordes),puntos_originales_distancia=falta,caras_actuales=[len(l.faces)for l in y.lods],error_huella_max=error.max(),minimo_suelo=min(close-suelo(suelo2[:,::2])))
  print(n,r['nombre'],r['largo'],r['distancias'],error.max(),r['caras_actuales'])
 save(root/'obra.json',dict(compiler=binhash,objetos=obras))
if __name__=='__main__':pasarelas(D/sys.argv[1])
