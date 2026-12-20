from pasos_de_via import *
from andenes import pesos,contorno,nodos
from scipy.optimize import minimize
def tramo(idx,metro):
 w=equi(ejes[idx]);j=min(max(int(metro),1),len(w)-2)
 return w[j],unit(w[j+1]-w[j-1])
def diseno(cruces):
 rutas={};retirar={5:[(1561,1663)],27:[(165,268)],85:[(274,396)],113:[(388,559)],36:[(0,82)],15:[(859,997),(3110,3210)],25:[(3290,3360),(3610,3878)],49:[(625,907)],50:[(1618,1818),(1950,2146)],68:[(170,383),(1170,1511)],84:[(339,472)],89:[(60,222)],105:[(116,242),(355,472)],106:[(1194,1267)],3:[(736,848)]}
 for nombre,r in cruces.items():
  g=np.asarray(r['centro']);f=np.asarray(r['normal']);t=np.asarray(r['tangente']);a,b=[np.array(s['p'])for s in r['lados']]
  rutas[nombre]=equi(np.array([a,g,b]),.4)
  def enlazar(key,n,k,sgn,lado,fin=3.):
   q,u=tramo(n,k)
   p,normal=(a,-f)if lado==-1 else (b,f)
   w=p+normal*fin
   c=arco(w,q,normal,u*sgn,.84)
   rutas[key]=equi(np.vstack([p,c]),.72)
  if nombre=='E1':
   enlazar('E1a',5,1561,-1,-1,2.1);enlazar('E1b',5,1663,1,1,2.0)
  elif nombre=='E2':
   enlazar('E2a',27,268,1,-1);enlazar('E2b',27,165,-1,1)
  elif nombre=='E3':
   enlazar('E3a',85,396,1,-1);enlazar('E3b',85,274,-1,1)
   enlazar('E3c',113,559,1,-1,5.);enlazar('E3d',113,388,-1,1,5.)
  elif nombre=='E4':
   enlazar('E4a',36,82,1,-1,3.)
   p=red()['2a'];idx=np.argmin(leng(p-b));rutas['E4b']=equi(np.vstack([b,p[idx]]),.66)
  elif nombre=='E5':
   # Aprovechar la Y ya existente hacia la parte sur del andén y ganar el camino norte sin bajar al pie del terraplén.
   p=red()['4b'];idx=np.argmin(leng(p-a));rutas['E5a']=equi(np.vstack([a,p[idx]]),.7)
   q,u=tramo(15,3210)
   v=rail[r['linea']];i=r['k'];ii=np.arange(i-2,i-17,-1)
   d=np.array([7.55,7.55,7.55,7.55,7.55,7.55,7.65,7.85,8.35,9.,10.,11.25,12.75,14.4,16.75])
   u0=v['p'][ii]+v['n'][ii]*d[:,None]
   pts=np.vstack([arco(b,u0[1],f,-t,.94),u0[2:-1],arco(u0[-1],q,u0[-1]-u0[-2],u,.97)])
   rutas['E5b']=equi(pts,.74)
 for n,s,p1,f in [(25,3290,[3462.12,6168.22],[.9,.55]),(106,1194,[8968.18,9503.88],[.22,1.])]:
  q,u=tramo(n,s);rutas['J'+str(n)]=arco(q,p1,u,f,.96)
 return rutas,retirar
def peones(base,titulo):
 cr={k:trazar(k,linea,n,nombre,base)for k,linea,n,nombre in propuesta}
 caminos,retirar=diseno(cr)
 (D/(titulo+'.json')).write_bytes(enc(dict(cruces=cr,caminos=caminos,retirar=retirar)))
 return cr,caminos
def perfil_tosno(base,dx=.98):
 r=rail['Vuelta'];k=4908;normal=r['n'][k];p=r['p'][k];fn=unit(r['p'][k+1]-r['p'][k-1])
 t=material_ferreo(p,90.)
 i,j=celda(*p)
 id0=(np.arange(j-9,j+10)[None,:]+2048*np.arange(i-9,i+10)[:,None]).ravel()
 g=nodos(id0);trans=(g-p)@normal;long=(g-p)@fn
 valido=~hum&~rv&~campo['navegable']&~campo['apoyos']&~campo['tren']&~campo['firme']&~vigente()['respeto']&(vial>14)&(agua>=15)
 z=id0[(trans>1.3)&(trans<26)&(long>-36)&(long<13)&valido.ravel()[id0]]
 pts=contorno(t,z)
 a,j,y=t.muestras(pts);u=pts[a];ac=y-suelo(u,base)
 B=pesos(u,z)
 con=np.unique(np.round(np.c_[B,np.maximum(0.,ac-.072)],7),axis=0)
 con=con[np.max(con[:,:-1],axis=1)>1.e-7]
 L=con[:,:-1];U=con[:,-1]
 mat=np.eye(len(z))*.34;v=np.zeros(len(z))
 def add(a,b,w):
  nonlocal mat,v
  mat+=w*a.T@a;v+=w*a.T@b
 g=nodos(z)
 for dv in (np.array([6,0]),np.array([0,6]),np.array([6,-6]),np.array([6,6])):
  left=pesos(g+dv,z);right=pesos(g-dv,z)
  add((2*np.eye(len(z))-left-right),np.zeros(len(z)),1.0*6/leng(dv))
 for side in (-1.,0.,1.):
  # Rampa norte. Transición al hombro superior del terraplén.
  pos=orientar('Vuelta',k,side,7.)[[0,2]]
  add(pesos(pos[None],z),np.array([r['y'][k]-.385])-suelo(pos[None],base),72.)
  q=p+fn*np.linspace(0,-29,36)[:,None]+normal*(7.95+side)
  a=pesos(q,z);b=suelo(q,base)
  add(np.diff(a,axis=0),-np.diff(b),41.)
  add(np.diff(a,axis=0,n=2),-np.diff(b,2),67.)
  add(a[:3],r['y'][k]-.395-b[:3],26.)
 res=minimize(lambda x:(x@mat@x*.5-v@x,mat@x-v),np.zeros(len(z)),jac=True,method='SLSQP',bounds=[(0.,dx)]*len(z),constraints=[{'type':'ineq','fun':lambda x:U-L@x,'jac':lambda x:-L}],options={'maxiter':250,'ftol':1.e-8})
 assert np.max(L@res.x-U,initial=0)<2.e-5
 fin=base.copy();w=res.x.copy();w[w<.002]=0.
 fin.ravel()[z]+=w;return fin
def revisar_rutas(cr,caminos,ter):
 for k,g in caminos.items():
  if k in cr:continue
  p=equi(g,.36);a=cum(p)
  dd=np.abs(np.diff(suelo(p,ter))/np.diff(a))
  t=cen=celda(*p.T)
  print(k,round(a[-1]),float(np.max(dd).round(2)),p[dd.argmax()].round(1),'tren',round(via().query(p)[0].min(),1),'agua',np.min(agua[cen]))
def prueba():
 t=perfil_tosno(definitivo())
 cr,cam=peones(t,'ramales')
 np.save(C/'hr.npy',t)
 revisar_rutas(cr,cam,t)
if __name__=='__main__':prueba()
