from rio import *
from scipy.optimize import minimize
vat=sorted([i for i in tig if 16828131<=i<=16828143 or 19395326<=i<=19395340],key=lambda i:(points(mR(i).lods[3])[19]+ubicR(i))[2])
G0=G.copy()
def aguaev(i):return points(mR(i).lods[-1])+ubicR(i)
@lru_cache(None)
def plan():
 # Una sola polilínea compartida entre las 28 piezas cortas del Tigoda.
 mats=[aguaev(i)for i in vat];assert all(len(a)==205 for a in mats)
 cortes=[t[:195].reshape(5,39,3)for t in mats]
 ar=[t[195:].reshape(5,2,3)for t in mats]
 d=np.array([np.max(abs(a[-1]-b[0]))for a,b in zip(cortes,cortes[1:])])
 print('uniones',len(d),'dif',np.max(d).round(5), [vat[k]for k in np.flatnonzero(d>.009)])
 assert np.max(d)<.15
 bank=np.concatenate([a[:-1]for a in cortes]+[cortes[-1][-1:]])
 flow=np.concatenate([a[:-1]for a in ar]+[ar[-1][-1:]])
 c=bank[:,19,::2];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
 # Eliminar el diente de las diagonales antes de ensanchar el interior de las curvas.
 env=fade(s/6.4)*fade((s[-1]-s)/8.)
 norm=normal(flow[:,0,::2]-flow[:,1,::2])
 A=gaussian_filter1d(c,1.26,axis=0,mode='nearest')
 dr=normal(np.gradient(A,axis=0)[:,::-1]*[1,-1])
 norm=normal(norm+(dr-norm)*env[:,None]*.59)
 u=np.array([0,5,9,13,16,22,29,34,41,46,54,60,67,73,79,84,89,95,101,108,116])
 def campo(x):return CubicSpline(u,x,bc_type='natural')(s)
 # Alternar bancos tendidos y orillas exteriores. La lámina mantiene la cota del tramo.
 iz=campo([1.62,1.98,2.52,2.26,1.86,1.64,1.90,2.44,2.18,1.72,2.02,2.61,2.29,1.76,1.83,2.21,2.40,2.03,1.75,1.80,1.8])
 de=campo([1.62,1.75,1.96,2.41,2.27,1.62,1.67,1.98,2.48,2.27,1.72,1.60,1.96,2.11,2.16,1.76,1.61,1.76,2.31,1.85,1.8])
 osc=campo([0,.09,.23,.49,.33,-.28,-.38,-.16,.41,.38,-.24,-.36,.06,.37,.11,-.22,.13,.34,.06,0,0])
 eje=c+env[:,None]*(A-c+osc[:,None]*norm)
 nuevo=bank.copy();agua=flow.copy()
 nuevo[:,19,::2]=eje
 for j,am in enumerate((iz,de)):
  k=1 if j else -1
  n=-k*norm
  bord=eje+n*am[:,None]
  agua[:,j,::2]=flow[:,j,::2]+env[:,None]*(bord-flow[:,j,::2])
  for col in range(1,20):
   idx=19+col*k;refp=bank[:,idx,::2]
   if col<=2:
    q=eje+n*(am*(.51 if col==1 else 1.0))[:,None]
   else:
    # Desplazar el pie de la orilla más que la parte alta sin invertir las franjas próximas.
    extra=np.linalg.norm(refp-bank[:,19+2*k,::2],axis=1)
    offset=bord-bank[:,19+2*k,::2]
    q=refp+offset*(1.-fade((extra-.80)/3.7))[:,None]
   nuevo[:,idx,::2]=refp+env[:,None]*(q-refp)
 # Peso uno en el centro. Los dos extremos se mantienen idénticos a los vecinos.
 print('longitud',s[-1],len(s),'orden',vat)
 return s,bank,nuevo,flow,agua,eje,env
def lamagua(q):return np.c_[q[:,0],np.full(len(q),1.45),q[:,1]]
def flu(q):return q.reshape(-1,3)[st31.strip_faces(len(q),2)]
def triangular(pts,nodos):
 x,z=pts.T;u=x/6;v=2047-z/6;j=u.astype('i4');i=v.astype('i4');u-=j;v-=i
 idx=np.full(grid.shape,-1,dtype='i4')
 for n,(x,z) in enumerate(nodos):idx[where(x,z)]=n
 A=np.zeros((len(pts),len(nodos)))
 for ii,jj,w in [(i,j,1-np.maximum(u,v)),(i+1,j+1,np.minimum(u,v)),(i,j+1,np.maximum(u-v,0)),(i+1,j,np.maximum(v-u,0))]:
  k=idx[ii,jj];a=k>=0
  A[np.flatnonzero(a),k[a]]=w[a]
 return A
def esculpir():
 s,bank,nuevo,flow,agua,eje,env=plan()
 # Llevar la vega hasta el labio, con la diagonal nativa de 6 m y los apoyos intactos.
 G[:]=G0
 a,b=np.meshgrid(np.arange(11388,11478,6),np.arange(6756,6864,6))
 pts=np.c_[a.ravel(),b.ravel()];x,z=pts.T
 tr=cKDTree(eje);r,k=tr.query(pts)
 t=suelo1(pts)
 alt=1.86+.103*np.cos(.24*x-.19*z)+.127*np.sin(.26*z+.14*x)+.043*np.sin(.77*x-.44*z)
 goal=t+np.clip(alt-t,0,.68)*fade((r-.7)/3.7)*fade((17.-r)/6.7)*fade((s[k]+.6)/4.2)*fade((s[-1]-s[k])/9.)
 areas=np.array([not protegido(where(x,z)) and not M['isla'][where(x,z)] for x,z in pts])
 obj=near([11432,6809],105,todo)
 fij=obj['matrix'][[names[i].startswith('dz/')for i in obj['model']],9::2]
 areas&=cKDTree(fij).query(pts)[0]>8.55
 areas&=goal>t+.015
 pts=pts[areas];delta=(goal-t)[areas];print('candidatos',len(pts))
 # Límites de relieve sobre el agua anterior y sobre la nueva. También en los bordes de piezas.
 w=localT('agua',11432,6812,82)
 w=np.vstack([w,flu(flow),flu(agua)])
 co=np.array([[a/10,b/10,1-(a+b)/10]for a in range(11)for b in range(11-a)])
 uv=np.einsum('mk,ikj->imj',co,w).reshape(-1,3);nearby,ff=tr.query(uv[:,::2]);uv=uv[nearby<8.]
 old=suelo1(uv[:,::2]);cap=np.maximum(uv[:,1]-.098-old,0.)
 A=triangular(uv[:,::2],pts);use=(A@delta)>cap+1.e-7;A=A[use];cap=cap[use]
 print('limites',len(A))
 if len(A):
  sol=minimize(lambda d:np.sum((d-delta)**2),np.zeros_like(delta),method='SLSQP',jac=lambda d:2*(d-delta),bounds=list(zip(0*delta,delta)),constraints=dict(type='ineq',fun=lambda d:cap-A@d,jac=lambda d:-A),options=dict(ftol=1.e-9,maxiter=80))
  assert sol.success and np.max(A@sol.x-cap)<.00001
  delta=sol.x
 plans=[]
 for (x,z),dv in zip(pts,delta):
  if dv<.012:continue
  key=where(x,z);q=float(G0[key]);G[key]=q+dv
  plans.append([int(x),int(z),q,float(G[key]),'Tigoda_vega'])
 assert np.max(suelo1(uv[:,::2])-np.maximum(uv[:,1]-.098,old))<.00001
 assert np.max(abs(suelo1(fij)-suelo(G0,*fij.T)))<.00001
 print('nodos',len(plans),'max',np.max(G-G0))
 return plans
def poner():
 G[:]=G0
 for x,z,h,val,n in read(D/'cotas.json'):
  assert h==G[where(x,z)] and not protegido(where(x,z))
  G[where(x,z)]=val
def wrp_final(out):
 poner();out.mkdir(exist_ok=True)
 src=a0/'baltic_trial.wrp';assert sha(src)==md['mundo']
 lista=names+md['terreno']['catalogo']
 a,recs,head,_,_=rawscene(src,lista)
 assert np.array_equal(a['heights'],G0)
 parts=a['sections'];assert list(parts)[-1]=='height'
 cut=sum(map(len,parts.values()))
 b=lzokay.compress(G[::-1].tobytes());assert lzokay.decompress(b,G.nbytes)==G[::-1].tobytes()
 target=out/'baltic_trial.wrp'
 if not target.exists():
  with src.open('rb') as f,target.open('xb') as g:
   g.write(head[:cut-len(parts['height'])]);g.write(b);f.seek(cut)
   import shutil
   shutil.copyfileobj(f,g,4*1024**2)
 doc,items,header,_,_=rawscene(target,lista)
 assert np.array_equal(recs,items) and np.array_equal(G,doc['heights'])
 assert doc['names']==lista and a['materials']==doc['materials']
 with src.open('rb') as f,target.open('rb')as g:
  f.seek(cut);g.seek(cut-len(parts['height'])+len(b))
  assert hashlib.file_digest(f,'sha256').digest()==hashlib.file_digest(g,'sha256').digest()
 assert all(doc['sections'][k]==e for k,e in parts.items()if k!='height')
 nuevo=dict(md['terreno']);nuevo.update(wrp=sha(target),base=md['mundo'],alturas=read(D/'cotas.json'),objetos=len(items),plantas=0,max_planta=0)
 save(out/'terreno.json',nuevo);print('Mundo',sha(target)[:12],len(items))
if __name__=='__main__':
 changes=esculpir();save(D/'cotas.json',changes)
 s,b,n,f,w,e,env=plan()
 for q in (b,n):
  t=q.reshape(-1,3)[st31.strip_faces(*q.shape[:2])]
  t0=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,1]
  print('triangulos',np.percentile(t0,[0,1,50,99,100]),np.sum(t0>=0),np.flatnonzero(t0>=0)[:12])
