from union_estaciones import *
def legado():
 met=[]
 for i,p in ejes.items():
  g=equi(p,.75);st=cum(g)
  ds=via().query(g)[0]
  for a,b in intervalos(ds<5.4):
   j=a+np.argmin(ds[a:b]);q=g[j]
   if ds[j]>.95:continue
   if any(leng(r['p']-q)<21 for r in met):continue
   f=unit(g[min(len(g)-1,j+5)]-g[max(0,j-5)])
   met.append(dict(eje=i,p=q,dir=f,ancho=st[b-1]-st[a],s=st[j]))
 return met
def nivelar(a,hc):
 q=a['p'];f=a['dir']
 k=celda(*q)
 if vial[k]<13 or agua[k]<16 or hum[k]or rv[k]or campo['apoyos'][k]:return 'paso próximo o zona sensible'
 if a['ancho']>=45:return 'traza longitudinal'
 if min(leng(np.array(e['pos'])-q)for e in stops)<52:return 'andenes'
 torre=material_ferreo(q)
 z=torre.top(q[None,:])[0]-suelo(q[None,:],hc)[0]
 a['escalon']=z
 if z>1 or z<.20:return 'estructura elevada'
 b=np.linspace(-5.4,5.4,31)
 s0=q+b[:,None]*f
 si,ds=celda(*q);idx=(np.arange(ds-4,ds+5)[None,:]+2048*np.arange(si-4,si+5)[:,None]).ravel()
 g=nodos(idx);u=g-q
 valido=(~hum)&~rv&~campo['navegable']&~campo['apoyos']&~campo['firme']&~campo['nucleo']&~campo['tren']&(vial>13)&(agua>=14)&(h>1.17)
 ix=idx[(leng(u)<18)&valido.ravel()[idx]&(hc.ravel()[idx]==h.ravel()[idx])]
 if not len(ix):return 'exclusión'
 pts=contorno(torre,ix)
 i,j,y=torre.muestras(pts);u=pts[i];ac=y-suelo(u,hc)
 B=pesos(u,ix)
 con=np.unique(np.round(np.c_[B,np.maximum(0.,ac-.072)],7),axis=0)
 con=con[np.max(con[:,:-1],axis=1)>1.e-7]
 if not len(con):return "sin suelo libre"
 L=con[:,:-1];U=con[:,-1]
 mat=np.eye(len(ix))*.68;v=np.zeros(len(ix))
 def add(a,b,w):
  nonlocal mat,v
  mat+=w*a.T@a;v+=w*a.T@b
 g=nodos(ix)
 for dv in (np.array([6,0]),np.array([0,6]),np.array([6,-6]),np.array([6,6])):
  left=pesos(g+dv,ix);right=pesos(g-dv,ix)
  add((2*np.eye(len(ix))-left-right),np.zeros(len(ix)),1.0*6/leng(dv))
 normal=perp(f)
 for off in [-1.4,0.,1.4]:
  t=q+np.linspace(-18,18,37)[:,None]*f+off*normal
  add(np.diff(pesos(t,ix),axis=0),-np.diff(suelo(t,hc)),7.)
  step=s0+off*normal
  covered=torre.top(step);ridge=covered-suelo(step,hc)
  rr=covered>0
  if rr.any():
   add(pesos(step[rr],ix),ridge[rr]-.080,43.)
   if off==0:
    g0=step[rr];d0=covered[rr]
 m=minimize(lambda x:(x@mat@x*.5-v@x,mat@x-v),np.zeros(len(ix)),jac=True,method='SLSQP',bounds=[(0.,.75)]*len(ix),constraints=[{'type':'ineq','fun':lambda x:U-L@x,'jac':lambda x:-L}],options={'maxiter':250,'ftol':1.e-8})
 assert np.max(L@m.x-U)<1.9e-5
 w=m.x.copy();w[w<.002]=0
 d=d0-suelo(g0,hc)-pesos(g0,ix)@w
 if max(d)>.17:return 'adaptar sendero'
 hc.ravel()[ix]+=w
 a['tras']=d0-suelo(g0,hc);a['nodos']=np.count_nonzero(w)
 return 'paso peatonal'
def hacer():
 hc=np.load(C/'hc.npy');met=legado()
 for a in met:
  a['tratamiento']=nivelar(a,hc)
  print(a['eje'],a['p'].round().astype(int).tolist(),a['tratamiento'],np.round(np.max(a.get('tras',[0])),3))
 np.save(C/'hd.npy',hc)
 (D/'pasos.json').write_bytes(enc(met))
if __name__=='__main__':hacer()
