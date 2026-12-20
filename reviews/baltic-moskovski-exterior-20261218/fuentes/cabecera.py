"""Cabecera de Moskovski. Se trabaja sobre cuatro matrices únicas de este WRP."""
from reconocer import *
from recurso import py
from fabrica import normal,unit,coords,cross,Z,U,V,Mesh
from materiales_juego import pareja
from modelo import WORK
LINEA=('blt_01_0023','blt_01_0022','blt_10_0002')
MUELLE,EXTREMO,VECINA=LINEA
PARALELA='blt_10_0001'
VIAS=(*LINEA,PARALELA)
def fuente():
 # Tres modelos revisados en las pasadas de ferrocarril y la pareja de la cola,
 # cuyo fuente quedó en via01 y se entrega a partir de esta edición.
 with zipfile.ZipFile(INS/'Baltic-Edicion.zip')as ed, (PARENT/PBO).open('rb') as f:
  _,tabla,_=table(PARENT/PBO)
  db={}
  for n in VIAS:
   (objeto,k,cen,mat),=read(EXT/'entorno.json')[n]
   assert k==WORLD+'/rail/'+n+'.p3d'
   name=n+'.p3d'
   if n==PARALELA:
    base=DEPS/'ferrocarril/via01'
    ml=(base/'project'/k).read_bytes()
    od=(base/'native/output'/name).read_bytes()
    assert code(ml)=='6ecfa34740c15232aa3a349c07accad1f821661a1749fe2aa355eca467abf964'
   else:ml=ed.read('mlod/'+k);od=ed.read('odol/'+k)
   assert od==get(f,tabla['rail/'+name])
   for key,b in [('mlod',ml),('odol',od)]:
    put(EXT/'fuente'/key/name,b)
   db[n]=dict(modelo=k,id=objeto,matriz=mat,mlod=code(ml),odol=code(od))
 save(EXT/'fuente'/'ferrocarril.json',db)
 return db
def carga(n):
 inst,=read(EXT/'entorno.json')[n]
 i,k,c,mat=inst
 m=py.P3D(io.BytesIO((EXT/'fuente/mlod'/(n+'.p3d')).read_bytes()))
 a=np.array(mat[:9]).reshape(3,3)
 q=np.array(mat[9:])
 assert np.allclose(a@a.T,np.eye(3))
 return m,lambda p:local(coords(p)@a+q),lambda p:(world(coords(p))-q)@a.T
def datos(l,tr):
 return tr(coords([v.coords for v in l.points]))
def pt(f,arr):return arr[[p.point_index for p in f.vertices]]
def material(f):return Path(f.texture).stem
def limite(l,tr,material_paso='concrete_ext'):
 pp=datos(l,tr)
 caras=[pt(f,pp)for f in l.faces if material(f)==material_paso]
 # Cada par de triángulos determina una pareja de secciones transversales.
 filas=[]
 for i in range(0,len(caras),2):
  q=np.unique(np.vstack(caras[i:i+2]),axis=0)
  assert len(q)==4
  b=q[np.argsort(-q[:,1])]
  a=b[:2];c=b[2:]
  for u in (a,c):u[:]=u[np.argsort(-u[:,0])]
  if i==0:filas.extend([a,c])
  elif np.allclose(filas[-1],a,atol=.00005):filas.append(c)
  elif np.allclose(filas[0],c,atol=.00005):filas.insert(0,a)
  else:raise ValueError((filas[-1],a,c))
 return coords(filas)
@lru_cache(None)
def tablero():
 a,ta,_=carga(MUELLE);b,tb,_=carga(EXTREMO)
 q,z=[limite(l,t)for l,t in ((a.lods[-1],ta),(b.lods[-1],tb))]
 assert abs(q[-1]-z[0]).max()<.0001
 data=np.concatenate((q,z[1:]))
 s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(data.mean(1),axis=0),axis=1))]
 assert len(s)==43 and np.max(abs(np.linalg.norm(data[:,1]-data[:,0],axis=1)-3.18))<.002
 return data,s
def posicion(d):
 q,s=tablero()
 i=np.clip(np.searchsorted(s,d,side='right')-1,0,len(s)-2)
 f=(d-s[i])/(s[i+1]-s[i])
 return q[i]+(q[i+1]-q[i])*f
if __name__=='__main__':
 p,s=tablero()
 print(len(s),'longitud',s[-1],s[::5].round(3))
 print(np.round(np.column_stack([s,p.mean(1)])[::4],3))
 for n in LINEA:
  m,tr,back=carga(n);l=m.lods[0];pp=datos(l,tr)
  if n==MUELLE:
   print('acceso',limite(m.lods[-1],tr,'wood_planks_ext').mean(1).round(3))
  for i in ({MUELLE:[0,52,1905,1928,1976,1988,1990,2090,2246,2294],EXTREMO:[1908,1950,1992,2034,2076],VECINA:[1879,1893]})[n]:
   f=l.faces[i]
   print(n[-4:],i,material(f)[:9],pt(f,pp).round(3).tolist())
