from pasos_sur import *
from pasarelas import ff,tablones,rodar,compilador,coords,binhash
datos={'S13d':(16832083,'b6015de2f1c39b935dee956979a99f0c1a403dfeb92816eb3881470ebfaf7905','8875d7c03111bfa5c33ef65875ea4f0a2e3a90aee487171d584ac0aa50d4a8ab'),
       'S14b':(16826308,'e42a98b08f9ff2cb8d9927645758d77939d99a163e3945d309f0cceff5b0c8ab','238af8a2c6f1e025d4e5f2ac45cc8361a49597d57838b7e1e02d9268506ba993')}
def fabricar(m,org,p):
 vis,g,mem,walk=m.lods
 for l in m.lods:l.properties['autocenter']='0'
 at=geo(p);L=p['largo'];mitad=.99
 def local(s,d,y=0):return at(s,d)-org+ff.UP*y
 def caja(a,b,ini,fin,off):return np.array([local(u,d,off)for u in (ini,fin)for d in (a,b)])
 # Tablero continuo en geometría y material de madera para los pasos. Las juntas sólo se ven.
 n=math.ceil(L/1.82);cortes=np.linspace(0,L,n+1)
 camino=np.array([[local(u,d)for d in (-ancho,ancho)]for u in cortes])
 ff.surface(walk,camino,rodar,2.,road=True)
 ff.body(g,camino-ff.UP*.022,camino-ff.UP*.157,True)
 tablas=round(L/.232)
 for j in range(tablas):
  ini=L*j/tablas+(.002 if j else 0)
  fin=L*(j+1)/tablas-(.002 if j<tablas-1 else 0)
  off=.007*math.sin(149*j+L);a=-ancho+off;b=ancho+off
  q=caja(a,b,ini,fin,0.)
  lo=q-.082*ff.UP
  v=.829*((j*.618033+.2*L)%1.);u=.019*(j%6)
  uv=np.array([[u,v],[u+.83,v],[u,v+.102],[u+.83,v+.102]])
  if j%3!=1:uv[:,0]=1.-uv[:,0]
  ff.block(vis,np.vstack([q,lo]),ff.BOX,tablones,np.vstack([uv,uv+[.02,.04]]))
 # Tres vigas curvas a paños y cabezales que enlazan los dos apoyos de cada margen.
 for w in (-.87,0.,.87):
  for j,k in pairwise(cortes):
   q=caja(w-.084,w+.084,j,k,-.075)
   ff.prism(vis,q,.232,ff.TIES)
  for j,k in pairwise(np.linspace(0,L,5)):
   ff.prism(g,caja(w-.083,w+.083,j,k,-.13),.154,'',True)
 pies=[]
 for u in p['pies']:
  q=caja(-1.04,1.04,u-.142,u+.142,-.294)
  ff.prism(vis,q,.19,ff.TIES);ff.prism(g,q,.19,'',True)
  for w in (-.87,.87):
   q=caja(w-.115,w+.115,u-.111,u+.111,-.462)
   down=q.copy();down[:,1]=suelo((q+org)[:,::2],terreno())-org[1]-.29
   assert np.min(q[:,1]-down[:,1])>.30
   ff.prism(vis,q,.45,ff.TIES,bottom=down);ff.prism(g,q,.45,'',True,bottom=down)
   pies.append(down+org)
 # Baranda, travesaño a media altura, remates y zócalo. Sin cantos de colisión hacia el interior.
 barrera=np.linspace(.245,L-.245,n+1)
 for w in (-mitad,mitad):
  for j in barrera:
   q=caja(w-.058,w+.058,j-.061,j+.061,.948)
   ff.prism(vis,q,1.09,ff.TIES)
   ff.prism(vis,caja(w-.061,w+.061,j-.065,j+.065,.947),.038,ff.IRON)
  for i,(j,k) in enumerate(pairwise(barrera)):
   for y,an,prof,tex in [(.956,.057,.091,tablones),(.508,.036,.081,ff.TIES),(.083,.055,.092,ff.TIES)]:
    lo=j-(.15 if not i and y>.8 else .012)
    hi=k+(.15 if i==n-1 and y>.8 else .012)
    ff.prism(vis,caja(w-an,w+an,lo,hi,y),prof,tex)
   q=caja(w-.054,w+.054,j-.07 if not i else j,k+.07 if i==n-1 else k,.948)
   ff.prism(g,q,.997,'',True)
 pt=np.vstack(pies)
 dist=plano_agua('vista')[0].dist(pt[:,::2],13)
 prof=suelo(pt[:,::2],terreno())-pt[:,1]
 assert dist.min()>.44 and prof.min()>.27
 return dict(paso=p['id'],perfil=p,ancho=ancho*2,libre=2*(mitad-.058),tablas=tablas,pies=pies,distancia_agua_pie=dist.min(),profundidad_pie=prof.min(),rasante=camino+org)
def caras_originales(l,xyz0):
 c=Counter()
 # Preservar el polígono orientado, tolerando únicamente rotaciones cíclicas de los índices.
 for sect in l.sections:
  tex=l.textures[sect.texture_index].lower() if sect.texture_index>=0 else ''
  for j in sect.get_face_indices(l.faces):
   a=tuple(tuple(i) for i in np.rint(xyz0[list(l.faces[j].vertex_indices)]*10000.).astype(int))
   c[(tex,min(a[k:]+a[:k]for k in range(len(a))))]+=1
 assert sum(c.values())==len(l.faces)
 return c
def crear(root):
 obras={}
 for nombre,(numero,sha0,sha1) in datos.items():
  origen,=(D/'origenes').glob('*'+str(numero)+'.p3d')
  j,=np.flatnonzero(ob['ids']==numero)
  ruta=ns[ob['model'][j]];mat=ob['matrix'][j].reshape(4,3);org=mat[3].astype(float)
  assert np.array_equal(mat[:3],np.eye(3)) and ruta.endswith('/'+origen.name)
  b=origen.read_bytes();assert code(b)==sha0 and code(recurso(ruta))==sha1
  m=ff.py.P3D(io.BytesIO(b));q=io.BytesIO();m.write(q);assert q.getvalue()==b
  v=fabricar(m,org,read(D/'pasosSur.json')[nombre])
  q=io.BytesIO();m.write(q);path=put(root/'project/rail'/origen.name,q.getvalue())
  obras[origen.name]=dict(**v,id=numero,origen=org,anterior=sha1,fuente=sha0,mlod=sha(path),ruta=ruta)
 if not (root/'native.log').exists():compilador(root)
 for n,r in obras.items():
  b=recurso(r['ruta']);q=(root/'native/output'/n).read_bytes()
  x,y=[od.ODOL.from_bytes(raw,strict=True)for raw in (b,q)]
  assert not x.lod_errors and not y.lod_errors
  antes=coords(x);hoy=coords(y)
  assert len(antes)==len(hoy)==4 and np.array_equal(xyz(y.model_info.bounding_center),np.zeros(3)),xyz(y.model_info.bounding_center)
  falta=[float(np.max(cKDTree(b1).query(a1)[0]))if len(a1)else 0. for a1,b1 in zip(antes,hoy)]
  assert max(falta)<.00025,falta
  for i,l in enumerate(x.lods):
   old=caras_originales(l,antes[i]);new=caras_originales(y.lods[i],hoy[i])
   assert not old-new,(i,len(old-new),next(iter(old-new)))
  l=y.lods[-1];assert abs(l.resolution-3e15)<1e9 and rodar in [s.lower().replace('/','\\')for s in l.textures]
  vertices=hoy[-1]+r['origen'];tabla=Plano(vertices[caras(l)])
  bordes=cKDTree(vertices).query(r['rasante'].reshape(-1,3))[0]
  assert max(bordes)<.00001
  p=r['perfil']
  prueba=geo(p)(np.linspace(.00015,p['largo']-.00015,201)[:,None],np.linspace(-ancho+.0002,ancho-.0002,23)).reshape(-1,3)
  close=tabla.top(prueba[:,::2]);error=np.abs(close-prueba[:,1])
  assert error.max()<.007,(n,error.max())
  diff=close-suelo(prueba[:,::2],terreno());assert min(diff)>-.005
  r.update(actual=code(q),error_nodos_max=max(bordes),puntos_originales_distancia=falta,caras_anteriores=[len(l.faces)for l in x.lods],caras_actuales=[len(l.faces)for l in y.lods],error_huella_max=error.max(),minimo_suelo=min(diff))
  print(n,p['largo'],r['distancia_agua_pie'],r['minimo_suelo'],error.max(),r['caras_actuales'])
 save(root/'obra.json',dict(compiler=binhash,objetos=obras))
if __name__=='__main__':crear(D/sys.argv[1])
