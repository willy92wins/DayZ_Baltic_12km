from perfilar_bajos import *
from scipy.optimize import differential_evolution
def resolver(t,centro,ajustes,x,ra,conservar,semilla=81):
 k=cel(np.array(centro))
 v=k[0]*Z+k[1]
 iz=np.array([v+a for a in ajustes])
 print(centro,mundo(iz),x['seguro'].flat[iz],flush=True)
 assert x['seguro'].flat[iz].all()
 pre=np.unique((iz[:,None,None]+ar).reshape(-1,2),axis=0)
 orig=pre[:,0];o=np.searchsorted([1,Z,Z+1],pre[:,1]-pre[:,0])
 assert np.all((orig[:,None]+AR[o])==pre)
 j=orig[:,None,None]+GEO[o]
 h=t.ravel()[j].astype(float)
 vec=(j[...,None]==iz)
 rg=h[:,:,[1,3]]-h[:,:,[0,2]]
 r=(vec[:,:,[1,3]].astype(float)-vec[:,:,[0,2]])
 old=t.flat[iz].astype(float)
 m=ra['pesos'];w=ra['indices']
 vc=np.stack([(m*(w==f)).sum(1)for f in iz],1)
 ii=vc.sum(1)>1.e-10
 pesos=vc[ii]
 z=read(E/'especies.json')
 tipo=[z[str(s)]['tipo']for s in ra['modelo'][ii]]
 previo=(t.ravel()[w[ii]]*m[ii]).sum(1)
 limite=np.minimum(np.where(np.array(tipo)=='carrizo',.07,.162),previo-.969)
 assert 'tronco'not in tipo
 s=t.ravel()[pre].astype(float)
 ojo=(pre[:,:,None]==iz).astype(float)
 niveles=np.array([.65,.70,.75,.80,.85])
 def perfil(a):
  d=a-old[:,None];nn=d.shape[-1]
  hi=(r.reshape(-1,len(iz))@d).reshape(*rg.shape,nn)+rg[:,:,:,None]
  g2=np.sqrt((hi*hi).sum(2))
  c=(hi[:,0]*hi[:,1]).sum(1)/np.clip(g2.prod(1),1.e-12,None)
  gi=np.rad2deg(np.arccos(np.clip(c,-1.,1.)))
  top=(ojo.reshape(-1,len(iz))@d).reshape(*s.shape,nn)+s[:,:,None]
  valid=(top.min(1)[None]<=niveles[:,None,None])&(top.max(1)[None]>niveles[:,None,None])
  return gi[None]*valid,np.max(g2,1)
 base,bordes=perfil(old[:,None])
 def merito(a):
  gi,f=perfil(a)
  penal=np.maximum(gi-27.,0.)
  mas60=(gi>60)&(base<=60)
  dif=gi-np.maximum(base+3.,60.)
  m=np.array([.34,.53,2.,.57,.48])[:,None,None]
  caida=(gi*.012+.0019*penal**2+.002*np.maximum(gi-49,0.)**2+.001*(gi/33.)**6)
  perdida=caida+np.maximum(dif,0.)**2*.16+mas60*6+np.maximum(gi-60.,0.)*mas60*.12
  cambio=(a-old[:,None])
  geo=np.maximum(f-np.maximum(1.43,bordes+.46),0.)
  pies=-pesos@cambio
  da=np.maximum(abs(pies)-limite[:,None],0.)
  return (perdida*m).sum((0,1))+np.sum(geo**2,0)*5.7+(da**2).sum(0)*1.e7+(pies**2).sum(0)*72.+(cambio**2).sum(0)*1.6+np.sum(abs(pies),0)*1.8
 limites=[(lo,min(hi,y) if conservar else hi)for y,(lo,hi)in zip(old,ajustes.values())]
 salida=differential_evolution(merito,limites,seed=semilla,init='sobol',popsize=14,vectorized=True,polish=False,maxiter=104,tol=1.e-7,updating='deferred')
 sol=np.round(salida.x,4)
 sol[abs(sol-old)<.00015]=old[abs(sol-old)<.00015]
 d=t.copy();d.flat[iz]=sol
 a=aristas(t,x['nivel'],iz);b=aristas(d,x['nivel'],iz)
 print('Antes',old.round(5),float(merito(old[:,None])[0]),'despues',sol.round(5),salida.fun,'asientos',((old-sol)@pesos.T).round(5),flush=True)
 for y,(q,g,i),(p,beta,h) in zip([.75,.65,.7,.8,.85],a,b):
  if y<=.75:print(y,sorted(g.round(1)[g>47].tolist(),reverse=True),'->',sorted(beta.round(1)[beta>47].tolist(),reverse=True))
 return d,iz
if __name__=='__main__':
 t=np.load(D/'N1/altura_prueba.npy');x=cargar();a=datos()
 for d in [{0:(-.15,.24),1:(.09,.629),2:(.88,1.18),2-Z:(.14,.6)},
  {0:(-.15,.24),1:(.09,.629),2:(.88,1.18),2-Z:(.14,.6),3:(1.30,1.55),3-Z:(.367,.49),Z:(.44,.63),Z+1:(1.724,1.89),Z+2:(1.75,1.91)}]:
  r,iz=resolver(t,[3144,7410],d,x,a,True)
 for d in [{0:(.712,.735),-Z:(-.52,-.088)},{0:(.512,.635),-Z:(-.52,-.088),1:(.945,1.17),Z:(1.921,2.1)}]:
  r,iz=resolver(t,[4176,8946],d,x,a,True)
