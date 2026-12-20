from contacto import *
from scipy.optimize import minimize
def nodos(ids):return np.stack([ids%2048,2047-ids//2048],1)*6.
def pesos(p,idx):
 v,w=tabla_nodo(p)
 j=np.searchsorted(idx,v).clip(0,len(idx)-1)
 a=np.zeros((len(p),len(idx)))
 np.add.at(a,(np.arange(len(v))[:,None],j),w*(idx[j]==v))
 return a
def contorno(q,idx,margen=12.):
 # Extremos lineales exactos. El máximo de diferencia de dos triangulaciones se da en un vértice o en el cruce entre aristas.
 vec=np.unique(np.ravel(idx[:,None]+np.array([0,1,-1,2048,-2048,2049,-2049,2047,-2047])))
 d=nodos(vec)
 a=np.vstack([d]*3);b=np.vstack([d+[0,6],d+[6,0],d+[6,-6]])
 ed=sh.linestrings(np.stack([a,b],1));tt=sh.get_exterior_ring(q.pol)
 i,j=q.tree.query(ed,predicate='intersects')
 if len(i):
  inter=sh.intersection(ed[i],tt[j]);xy=sh.get_coordinates(inter)
 else:xy=np.empty((0,2))
 pts=np.unique(np.round(np.vstack([d,q.t[np.unique(j),:,:][:,:,::2].reshape(-1,2),xy]),6),axis=0)
 return pts
def salida(e,k,t,v,f):
 c=t+v*3.93
 iy,ix=celda(*c)
 nodes=np.arange(-4,5)+ix+2048*(iy+np.arange(-4,5)[:,None])
 ids=nodes.ravel();xy=nodos(ids)
 d=xy-c;l=leng(d);z=h.ravel()[ids]
 protegido=hum|rv|campo['navegable']|campo['apoyos']|campo['firme']|campo['nucleo']|wt
 permite=(~protegido)&(vial>12)&(agua>=12)&(h>1.16)
 usado=permite.ravel()[ids]&(l<=16.)
 idx=ids[usado]
 plataforma=material_ferreo(t)
 x=t+np.linspace(2.90,4.78,12)[:,None]*v
 y=plataforma.top(x-.002*f)
 assert np.all(abs(y-rail[e['line']]['y'][k]-.055)<.003)
 dev=y-suelo(x)
 if not len(idx):return idx,np.empty(0),dev,dev,0
 a=pesos(x,idx)
 pts=contorno(plataforma,idx)
 # El lecho existente está 5,5 cm por debajo de Roadway. Hay que mantenerlo cubierto.
 ir,it,altura_m=plataforma.muestras(pts);u=pts[ir]
 B=pesos(u,idx)
 holg=altura_m-suelo(u)
 dis=np.abs((u-t)@v)
 vec_alt=altura_m-np.interp((u-t)@f,[-20,0,20],[y.mean()]*3)
 exterior=((u-t)@v>2.50)&((u-t)@f<.002)&((u-t)@v<5.13)&(vec_alt>-.06)
 techo=np.maximum(.0,holg-np.where(exterior,.023,.074))
 fl=B.max(1)>1.e-7
 con=np.unique(np.round(np.c_[B[fl],techo[fl]],7),axis=0)
 # Curvatura suave y llegada casi horizontal al plano de hormigón.
 vnodes=np.unique((idx[:,None]+np.array([0,1,-1,2048,-2048])).ravel())
 mx=nodos(vnodes);m1=pesos(mx,idx)
 energy=[]
 for dv in (np.array([6,0]),np.array([0,6]),np.array([6,-6]),np.array([6,6])):
  dl=pesos(mx+dv,idx);dr=pesos(mx-dv,idx)
  energy.append((2*m1-dl-dr)*6/leng(dv))
 xx=t+np.linspace(3.0,4.85,4)[None,:,None]*v+np.linspace(.0,13,16)[:,None,None]*f
 aa=pesos(xx.reshape(-1,2),idx).reshape(len(xx),-1,len(idx))
 perfil=np.diff(aa,axis=0).reshape(-1,len(idx))
 dperfil=np.diff(suelo(xx.reshape(-1,2)).reshape(len(xx),-1),axis=0).ravel()
 # Restricción unilateral del firme. Peso extra en la huella central de salida.
 G=np.vstack(energy)
 mat=G.T@G+np.eye(len(idx))*.16+26.*perfil.T@perfil
 obj=-26.*perfil.T@dperfil
 mat+=820.*a.T@a;obj+=820.*a.T@(dev-.056)
 L=con[:,:-1];U=con[:,-1]
 r=minimize(lambda x:(x@mat@x*.5-obj@x,mat@x-obj),np.zeros(len(idx)),jac=True,method='SLSQP',bounds=[(0.,.77)]*len(idx),constraints=[{'type':'ineq','fun':lambda x:U-L@x,'jac':lambda x:-L}],options={'maxiter':300,'ftol':1.e-8})
 assert np.max(L@r.x-U,initial=0)<2.e-5,(r.message,e['name'])
 w=np.where(r.x>.001,r.x,0)
 quiebre=dev-a@w
 return idx,w,dev,quiebre,np.max(np.abs(dperfil+perfil@w))/(13/15)
def fabricar():
 hh=h.copy();informe=[];ocup=set()
 for i,e,k,s,t,v,f in estaciones():
  idx,w,d1,d2,maxp=salida(e,k,t,v,f)
  identificador=str(i+1)+('a'if s==-1 else 'b')
  publicar=bool(np.max(d2)<.18 and maxp<.145)
  print(identificador,e['name'],round(d1.mean(),2),'→',np.round([d2.min(),d2.mean(),d2.max(),maxp],3),len(idx),publicar,flush=True)
  if publicar:
   assert not ocup.intersection(idx[w>0]);ocup.update(idx[w>0])
   hh.ravel()[idx]+=w
  inicio=t+v*3.93
  informe.append(dict(id=identificador,nombre=e['name'],lado=s,inicio=inicio,salida=f,normal=v,antes=d1,propuesta=d2,pendiente=maxp,aplicar=publicar))
 file=D/'accesos.json';file.write_bytes(enc(informe))
 np.save(C/'ha.npy',hh)
if __name__=='__main__':fabricar()
