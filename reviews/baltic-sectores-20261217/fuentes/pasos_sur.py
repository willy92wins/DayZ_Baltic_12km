from sur import *
ancho=1.07
def rotar(n,a):
 a=np.deg2rad(a);return np.cos(a)*n+np.sin(a)*perp(n)
def puente(k,p,n,f):
 t=terreno()
 pl,ids=plano_agua('vista')
 ix=pl.tree.query(sh.Point(p),predicate='dwithin',distance=32)
 cerca=Plano(pl.t[ix])
 config=[]
 # El tablón apoya sobre la corona seca de ambas riberas, sin despejar el talud ni enterrar la madera de la veta superior.
 for deg in np.arange(-26,27,3):
  v=rotar(n,deg);w=perp(v)
  v1,v2,v3=np.meshgrid(np.arange(-14,14.1,1.),np.arange(5.5,12.51,.5),np.arange(5.5,12.51,.5),indexing='ij')
  offsets,l,r=[q.ravel()for q in [v1,v2,v3]]
  b=p+offsets[:,None]*v
  ends=np.stack([b-w*l[:,None],b+w*r[:,None]],axis=1)
  dist=np.linspace(-ancho,ancho,7)
  toes=ends[:,:,None,:]+dist[None,None,:,None]*v
  z0=suelo(toes.reshape(-1,2),t).reshape(len(b),2,-1)
  zz=z0[:,:,[0,-1]]+.039
  delta=zz[:,:,:1]+(zz[:,:,1:]-zz[:,:,:1])*np.linspace(0,1,7)-z0
  fw=ends[:,1]-ends[:,0]
  slope=np.max(abs(zz[:,1]-zz[:,0]),1)/(l+r)
  tilt=np.max(abs(zz[:,:,0]-zz[:,:,1]),1)/(2*ancho)
  mh=delta.min((1,2));mb=delta.max((1,2))
  good=(mh>.014)&(mb<.085)&(slope<.066)&(tilt<.071)&(l+r<21.)
  if not good.any():continue
  cost=np.full(len(b),1.e9)
  x=ends[good,0];A=np.linspace(0.,1.,45)[None,:,None]
  eje=x[:,None,:]+A*fw[good,None,:]
  W=np.linspace(0.,1.,5)
  pt=eje[:,:,None,:]+v*(W[:,None]*2-1)*ancho
  sh0=suelo(pt.reshape(-1,2),t).reshape(pt.shape[:-1])
  camber=4*A*(1-A)*.15
  re=zz[good,0,None,:]+A*(zz[good,1,None,:]-zz[good,0,None,:])
  top=camber+re[:,:,:1]+W*(re[:,:,1:]-re[:,:,:1])
  below=top-sh0
  off=np.array([-5.,-2.,1.,3.,5.])
  extra=ends[good][:,:,None,:]+np.array([-1,1])[None,:,None,None]*w*off[None,:,None]
  hu=suelo(extra.reshape(-1,2),t).reshape(extra.shape[:-1])
  app=np.max(abs(np.diff(hu[:,:,2:],axis=2)),axis=(1,2))*.5
  g0=(below.min((1,2))>.003)&(below.max((1,2))>1.0)&(app<.165)
  if not g0.any():continue
  keep=np.flatnonzero(good)[g0]
  coste=slope[keep]*6+tilt[keep]*7+app[g0]*4+abs(deg)*.012+(l+r)[keep]*.047+abs(offsets[keep])*.02+np.abs(l[keep]-r[keep])*.013
  j=np.argmin(coste);i=keep[j]
  config.append((coste[j],dict(id=k,centro=b[i],normal=v,tangente=w,ini=l[i],fin=r[i],eje=ends[i],altura=zz[i],largo=l[i]+r[i],pendiente=slope[i],inclinacion=tilt[i],desnivel_max=mb[i],acceso=app[g0][j],valor=coste[j])))
 if not config:raise ValueError(k)
 out=min(config,key=lambda z:z[0])[1]
 arco=geo(out)
 points=arco(np.linspace(0,out['largo'],241)[:,None],np.linspace(-ancho,ancho,11)[None,:]).reshape(-1,3)
 suelo0=suelo(points[:,::2],t);h0=cerca.top(points[:,::2]);prob=points[:,1]-h0
 assert prob.min()>.85 and np.min(points[:,1]-suelo0)>-.015
 out['sobre_agua']=prob.min()
 out['extremos_suelo_min']=np.min(points[:,1]-suelo0)
 # Apoyos exteriores al cauce, un único vano entre estribos.
 m=np.arange(.62,out['largo']*.5,.13)
 dos=np.stack([m,out['largo']-m],1)
 base=arco(dos[:,:,None],np.array([-.87,.87])).reshape(-1,3)
 ancho0=cerca.dist(base[:,::2],20).reshape(len(m),2,2)
 dep=base[:,1]-suelo(base[:,::2],t)
 cie=dep.reshape(len(m),2,2)
 ok=(ancho0.min((1,2))>.75)&(cie.min((1,2))>.375)
 if not ok.any():
  ok=(ancho0.min((1,2))>.38)&(cie.min((1,2))>.32)
 j=np.flatnonzero(ok)[-1]
 out['pies']=dos[j].tolist()
 out['luz']=dos[j,1]-dos[j,0]
 out['distancia_lamina']=ancho0[j].min()
 out['canto']=cie[j].min()
 return out
def geo(a):
 e=np.asarray(a['eje'])[0];v=np.asarray(a['normal']);w=np.asarray(a['tangente']);y=np.asarray(a['altura'])
 def local(s,r):
  s,r=np.broadcast_arrays(np.asarray(s),np.asarray(r))
  q=e+w*s[...,None]+v*r[...,None]
  u=s/a['largo'];z=y[0]+u[...,None]*(y[1]-y[0])
  top=z[...,0]+(r+ancho)/(2*ancho)*(z[...,1]-z[...,0])+.15*4*u*(1-u)
  return np.stack([q[...,0],top,q[...,1]],axis=-1)
 return local
def formar():
 lista={}
 for n,p,u,d in ejes_de_paso():
  if n=='S13b':continue
  q=puente(n,p,u,d)
  print(n,[(k,round(float(q[k]),3))for k in ('largo','luz','pendiente','inclinacion','desnivel_max','acceso','sobre_agua','distancia_lamina','canto')],flush=True)
  lista[n]=q
 (D/'pasosSur.json').write_bytes(enc(lista))
if __name__=='__main__':formar()
