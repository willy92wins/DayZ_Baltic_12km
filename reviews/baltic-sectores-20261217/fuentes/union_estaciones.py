from arcenes import *
from andenes import pesos,contorno
from scipy.optimize import minimize
def proponer():
 original={i['id']:i for i in read(D/'etapaB.json')}
 union={'1a':('1b',36,1),'5b':('5a',96,2),'6b':('6a',168,0),'7a':('7b',61,1),'10b':('10a',48,1),'11b':('11a',104,0),'13a':('13b',16,1)}
 salida=[]
 for a in actualizacion():
  idd=a['id'];r=original[idd].copy();t=np.array(r['p']);u=np.asarray(a['inicio'])
  v=np.asarray(a['normal']);f=np.asarray(a['salida'])
  if idd in union:
   n,rr,modo=union[idd];camino=np.asarray(original[n]['p']);destino=camino[np.argmin(abs(cum(camino)-rr))]
   if modo==0:
    kk=115 if idd=='6b'else 59
    p0=t[np.argmin(abs(cum(t)-kk))]
    cross=hallar(p0,[destino],amp=72,objetivo=destino,radio=4,permit_hum=idd=='11b')
    if not cross:raise ValueError(idd)
    seq=np.vstack([t[cum(t)<kk],cross['p'],destino])
   elif idd=='13a':
    seq=np.vstack([u,u+f*3+v,u+v*11+f*4,u+v*15-f*4,u+v*17-f*22,u+v*14-f*40,destino])
   elif idd=='10b':
    seq=np.vstack([u,u+f*4+v,u+v*10+f*3,u+v*17-f*11,u+v*20-f*46,destino])
   else:
    seq=np.vstack([u,u+f*4+v,u+v*11+f*4,u+v*16-f*6,u+v*19-f*24,destino]) if modo==1 else np.vstack([t[:31],.63*t[30]+.37*destino+v*17,.39*t[30]+.61*destino+v*24,destino])
   seq=seq[np.r_[True,leng(np.diff(seq,axis=0))>.12]]
   q,calc,sg=ruta(seq,False,3.54)
   r.update(p=q,clase='sendero',eje=n,geo=calc,sigma=sg,origen=seq)
  r['p']=np.asarray(r['p'])
  salida.append(r)
 return salida
def rampa(p,hc,idd):
 from andenes import nodos
 # Ajuste de la vaguada del lado de tierra. Se conserva la plataforma de arranque y cada superficie de vía.
 t=np.asarray(p);q=equi(t[cum(t)<39],1.2)
 dc=cum(q)
 alt=suelo(q,hc)
 eje=q[0];r=material_ferreo(eje,105.)
 y,x=celda(*np.mean(q,0))
 idx=(np.arange(x-7,x+8)[None,:]+2048*np.arange(y-7,y+8)[:,None]).ravel()
 g=nodos(idx);sel1=cKDTree(q).query(g)[0]<12
 dl=leng(g-eje);ids=idx[sel1&(dl>2.)]
 # El desmonte es local. Cuando existe una isla grande, la huella seca exterior al núcleo se mantiene dentro de la isla.
 ok=(~hum)&~rv&~campo['navegable']&~campo['apoyos']&~campo['firme']&~campo['nucleo']&(vial>14)&(agua>=14)&(h>1.17)
 ids=ids[ok.ravel()[ids]]
 if not len(ids):return
 pts=contorno(r,ids)
 i,j,y=r.muestras(pts);u=pts[i];ac=y-suelo(u,hc)
 B=pesos(u,ids)
 con=np.unique(np.round(np.c_[B,np.maximum(0.,ac-.074)],7),axis=0)
 con=con[np.max(con[:,:-1],axis=1)>1.e-7]
 L=con[:,:-1];U=con[:,-1]
 p0=pesos(q[:2],ids);L=np.vstack([L,p0]);U=np.r_[U,[.002,.013]]
 mat=np.eye(len(ids))*.48;v=np.zeros(len(ids))
 def add(a,b,w):
  nonlocal mat,v
  mat+=w*a.T@a;v+=w*a.T@b
 # Penalizar cambios de pendiente en planta y en el sentido de marcha.
 g=nodos(ids)
 for dv in (np.array([6,0]),np.array([0,6]),np.array([6,-6]),np.array([6,6])):
  left=pesos(g+dv,ids);right=pesos(g-dv,ids)
  add((2*np.eye(len(ids))-left-right),np.zeros(len(ids)),.65*6/leng(dv))
 normal=unit(perp(np.gradient(q,axis=0)))
 for l in [-1,0.,1.]:
  step=q+l*normal
  a=pesos(step,ids);b=suelo(step,hc)
  add(np.diff(a,axis=0),-np.diff(b),58.)
  add(np.diff(a,n=2,axis=0),-np.diff(b,n=2),130.)
  add(a[:1],np.zeros(1),310.)
  # Cubrir la depresión junto a los terraplenes sin bajar el terreno.
  if idd[0]in ['4','9']:
   target=np.maximum(b,alt[0]-.091*dc)
   add(a,target-b,5.)
 m=minimize(lambda x:(x@mat@x*.5-v@x,mat@x-v),np.zeros(len(ids)),jac=True,method='SLSQP',bounds=[(0.,1.58)]*len(ids),constraints=[{'type':'ineq','fun':lambda x:U-L@x,'jac':lambda x:-L}],options={'maxiter':250,'ftol':1.e-8})
 assert np.max(L@m.x-U)<1.9e-5,(idd,m.message)
 w=m.x.copy();w[w<.002]=0
 hc.ravel()[ids]+=w
def publicar():
 sim=proponer();hc=hb().copy()
 for a in sim:
  t=a['p'];ix=a['id']
  if a['geo']['maxima']>.138 and ix not in ('11a','11b'):
   rampa(t,hc,ix)
 for a in sim:
  p=equi(a['p'],.45);s=cum(p);y=suelo(p,hc)
  a['geo']['inclinacion_final']=np.max(abs(np.diff(y)/np.diff(s)))
  a['geo']['p95_final']=np.percentile(abs(np.diff(y)/np.diff(s)),95)
  m=a['geo'];print(a['id'],a['clase'],a['eje'],round(m['longitud']),np.round([m['inclinacion_final'],m['p95_final'],m['curva'],m['vias']],2),m['agua'],int(m['húmedo']))
 print('nodos',int(np.count_nonzero(hc-hb())),np.max(hc-hb()))
 (D/'etapaC.json').write_bytes(enc(sim));np.save(C/'hc.npy',hc)
if __name__=='__main__':publicar()
