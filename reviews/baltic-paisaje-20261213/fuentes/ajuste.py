from fuente import *
def resolver(work):
 # Project the two faces independently. Only shorten steps contributing to excess grade.
 # Scaling toward zero only keeps all active water, gravel, carrier and root constraints.
 prior=pisos(h);bound=np.minimum(prior+.87,np.maximum(prior+.008,4.189))
 trial=work.copy()
 for i in range(90):
  if i%12==0 or i<4:
   r,c=np.nonzero(pisos(h+trial)>bound+.0005)
   index=r*2048+c
   limit=bound[r,c]
   if not len(index):break
   if i%12==0:print('restricciones',i,len(index))
  anybad=False
  for middle in [1,2048]:
   nodes=index[:,None]+[0,middle,2049]
   val=trial.ravel()[nodes].astype('f8')
   height=h.ravel()[nodes]+val
   d=height[:,::2]-height[:,1,None]
   err=(d*d).sum(axis=1)-limit**2
   bad=err>.0001
   if not bad.any():continue
   anybad=True
   d=d[bad];val=val[bad];nodes=nodes[bad];err=err[bad]
   grad=np.column_stack([d[:,0],-d.sum(1),d[:,1]])
   inc=val*grad>0
   give=val*inc;u=give[:,::2]-give[:,1,None]
   l=(d*u).sum(1);m=(u*u).sum(1)
   f=np.minimum(1,1.016*err/np.maximum(l+np.sqrt(np.maximum(0,l*l-err*m)),1e-14))
   active=np.where(inc,1-f[:,None],1.)
   if i>58:active*=0.
   # Simultaneous projections, strongest binding condition wins.
   unique,rev=np.unique(nodes.ravel(),return_inverse=True)
   shrink=np.ones(len(unique))
   np.minimum.at(shrink,rev,active.ravel())
   trial.ravel()[unique]*=shrink
  if not anybad:
   if not (pisos(h+trial)>bound+.0005).any():break
   r,c=np.nonzero(pisos(h+trial)>bound+.0005);index=r*2048+c;limit=bound[r,c]
 assert np.all(pisos(h+trial)<=bound+.001)
 return trial
