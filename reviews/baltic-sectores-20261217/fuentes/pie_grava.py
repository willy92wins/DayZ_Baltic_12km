from repartir_grava import *
def separa(q):
 return q[...,1]-suelo(q[...,::2].reshape(-1,2),tfin).reshape(q.shape[:-1])
def siguiente(end0):
 # Seguir el borde de la propia pieza. Cuando el talud remata en la boca, el faldón cruza la junta hasta hundirse.
 propietarios=[];nombre=end0['nombre'];an=anillo(nombre);tr=np.asarray(end0['p'])
 p=tr[1];d=-np.asarray(end0['fuera']);cota=separa(p)
 ff0=[p];norm=[];nr=unit((tr[1]-tr[0])*ff.VEC)
 for _ in range(160):
  if cota<-.052:break
  vert=np.unique(an[leng(an-p).min(1)<.00008].reshape(-1,3),axis=0)
  nr=ff.x3((np.array([-d[1],d[0]])*np.sign(cruza(d,nr[::2])))[None,:],np.zeros(1))[0]
  t=vert[((vert-p)[:,::2]@d>.32)&(abs((vert-p)@nr)<.22)]
  if not len(t):
   r=reg[nombre]
   ns=[k for k,u in reg.items()if k!=nombre and u['key']==r['key']and (r['a']==u['b'] or r['b']==u['a'])and leng(anillo(k)-p).min(initial=1)<.00008]
   assert len(ns)==1,(nombre,p,d,cota,len(vert))
   nombre=ns[0];an=anillo(nombre);continue
  assert len(t)==1,(nombre,p,vert,t)
  propietarios.append(nombre);norm.append(nr)
  u=unit((t[0]-p)[::2]);assert d@u>.987
  d=u;ff0.append(t[0]);p=t[0];cota=separa(p)
 assert cota<-.052,(p,end0['nombre'],cota)
 return np.asarray(ff0[1:]).reshape(-1,3),propietarios,np.array(norm).reshape(-1,3)
def vuelo(p,a,b):
 v,n,z=unir(p,a,b)
 q=v[:,2]
 aa,ia,na=siguiente(a);bb,ib,nb=siguiente(b)
 dueños=np.array(ia[::-1]+[arr[a['otros']]['nombre']]*(len(q)-1)+ib)
 linea=np.vstack([aa[::-1],q,bb])
 normales=np.vstack([na[::-1],n,nb])
 # Incluir cambios de pendiente en el centro de las aristas aunque los dos vértices ya estén bajo tierra.
 mid=np.linspace(0,1,25)[None,:,None]
 def muestra(x):return x[:-1,None,:]*(1.-mid)+x[1:,None,:]*mid
 maximo=separa(muestra(linea)).max(1)
 dentro=maximo>-.028
 if not np.any(dentro):return [],float(maximo.max()),(v,n)
 cant=np.maximum(.11,(separa(linea)+.08)*1.29)
 dest=linea+cant[:,None]*(normales-.745*ff.UP)
 # El pie viejo está a 0,44 m de la corona. Enterrar el borde, incluso sobre los triángulos descendentes.
 for k in range(3):
  error=separa(muestra(dest)).max(1)+.046
  acum=np.maximum(np.r_[error,0],np.r_[0,error])
  dest[:,1]-=acum
  if error.max()<0:break
 idx=np.flatnonzero(dentro)
 assert max(abs((dest-linea)[:,1]))<.69,(dueños[0],max(abs((dest-linea)[:,1])))
 bajo=separa(muestra(dest)).max(1)
 assert max(bajo[idx])<-.03
 a0=np.flatnonzero(np.diff(np.r_[False,dentro,False].astype(int)))
 tr=[]
 for j,k in a0.reshape(-1,2):
  u=linea[j:k+1];v2=dest[j:k+1]
  assert max(separa(np.linspace(u[[0,-1]],v2[[0,-1]],30)).ravel())<-.009
  assert sh.LineString(u[:,::2]).is_simple and sh.LineString(v2[:,::2]).is_simple
  cortes=[j,*list(j+1+np.flatnonzero(dueños[j+1:k]!=dueños[j:k-1])),k]
  for i0,i1 in pairwise(cortes):
   tr.append((np.stack([linea[i0:i1+1],dest[i0:i1+1]],1),normales[i0:i1+1],dueños[i0]))
 return tr,float(np.where(dentro,bajo,maximo).max()),(v,n)
def extender(lod,datos,normales,org):
 p=(datos-org).reshape(-1,3);uv=(p[:,::2]+np.remainder(org[::2],2.))*.5
 idx=len(lod.faces);dst=len(lod.points)
 faces=[f for k in range(0,len(p)-2,2)for f in [(k,k+1,k+2),(k+1,k+3,k+2)]]
 ff.block(lod,p,faces,ff.GRAVEL,uv,orient=ff.UP)
 start=len(lod.facenormals)
 for n in normales:
  for f in (.56,.82):lod.facenormals.append(tuple(-unit(ff.UP+f*n)))
 out=[]
 for face in lod.faces[idx:]:
  t=vertex(lod,face);vec=unit(np.cross(t[1]-t[0],t[2]-t[0]))
  assert vec[1]<-.37,vec
  for v in face.vertices:
   n=v.point_index-dst
   v.normal_index=n+start
   assert n>=0 and n<len(p)
  out.append(t)
 return np.array(out)
def comprobar_pies():
 alto=[];fac=[];orig=[];borde=[]
 for n,g in grupos_lote():
  for p,a,b in g:
   tr,y,s=vuelo(p,a,b)
   alto.append(y);orig.extend(separa(s[0][:,2]))
   for q,nm,owner in tr:
    fac.append(len(q)-1)
    f=q[:,:,::2]
    borde.extend(sh.Polygon(np.vstack([f[j],f[j+1,::-1]]))for j in range(len(f)-1))
 assert all(p.is_valid for p in borde)
 uni=sh.union_all(borde)
 assert sum(p.area for p in borde)-uni.area<.0001
 for pl in [Plano(fisico()),hidrografia()]:
  assert not len(pl.tree.query(uni,predicate='intersects'))
 print(len(alto),len(fac),sum(fac),np.round([max(orig),max(alto),uni.area],4),flush=True)
if __name__=='__main__':comprobar_pies()
