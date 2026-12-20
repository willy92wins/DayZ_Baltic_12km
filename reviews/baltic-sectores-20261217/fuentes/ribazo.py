from brazos import *
def mezcla(o,s):
 return mix(s,.7,6.1)*(1.-mix(s,o.L-6.12,o.L-.71))
def cerca_paso(o,s):
 return 1.-mix(abs(s-o.mitad),1.85,7.36)
def ancho0(o,s,lado):
 # Perfil independiente de cada orilla, en metros. Las curvas apartan la vena profunda de la playa de gravas.
 peq=o.k==s13
 a=1.09 if peq else getattr(o,'ancho',1.21)
 med=a+.116*np.sin(.43*s-.48)+.096*np.sin(.241*s+1.75)+.057*np.sin(.879*s-1.42)
 asim=lado*(.126*np.cos(.53*s+.97)+.05*np.sin(.944*s))
 w=med+asim
 junto=cerca_paso(o,s);qr=1.0+.11*np.sin(.59*s+lado)
 fin=np.where(s<.5*o.L,.835*o.ancho0[0],.77*o.ancho0[1])
 if peq:fin=np.where(s>o.L*.5,.92,fin)
 x=mezcla(o,s)
 return (x*w+(1.-x)*fin)*(1.-junto)+qr*junto
def fondo(o,s,d):
 # Sección de arroyo en U, sin una línea de vértices en el centro que haga una V.
 anch=ancho0(o,s,np.sign(d))
 rel=abs(d)/anch
 w=.395+.049*np.sin(.49*s)+.038*np.cos(.32*s-1.1)
 ac=np.minimum(rel,1.)
 seco=np.maximum(abs(d)-anch,0)
 ruido=.027*(np.sin(2.4*d+.94*s)+.57*np.sin(1.82*s-.74*d))
 v=-(1.-ac**2.25)*w+seco*(.31+.041*np.cos(.48*s+np.sign(d)))+ruido*(1.-mix(rel,.56,.996))
 return o.agua(s)+v
def restringir(o):
 q0=param[o.k];w=arco(q0)
 p=w(np.array([0,q0['largo']])[:,None],np.linspace(-1.1,1.1,31)).reshape(-1,3)
 orilla=[o.pies[:,::2],p[:,::2],o.plantas[:,::2]]
 if hasattr(o,'quietos'):orilla.append(o.quietos)
 for k,t in caminos().items():
  v=equi(t,.33);u=v[np.max(abs(v-o.p),1)<86]
  if not len(u):continue
  if k==o.k:
   u=u[~sh.contains_xy(o.tablero,u[:,0],u[:,1])]
  elif cKDTree(o.raw).query(u)[0].min()<10:raise ValueError(k)
  orilla.append(u)
 # Conservar además las referencias de la vegetación y elementos no vegetales, y el contacto de la pieza anterior y posterior.
 for k in o.juntas[0],o.juntas[-1]:
  puntos=np.linspace(*k,14)[:,::2]
  # El borde del agua superior de Pliussa está enterrado en el talud. Sujetar el centro y
  # las uniones con los modelos y verificar directamente la cubierta en las dos puntas.
  if getattr(o,'nombre',None)=='pliussa_alto'and k is o.juntas[-1]:puntos=puntos[:-2]
  orilla.append(puntos)
 a,b=tabla_nodo(np.vstack(orilla))
 return np.unique(a[b>.000001]),np.vstack(orilla)
class Excava:
 def __init__(self,o):
  self.o=o
  s,d=np.meshgrid(np.linspace(0,o.L,math.ceil(o.L/.26)+1),np.linspace(-5.4,5.4,47))
  s=s.ravel();d=d.ravel()
  q=o.xyz(s,d)
  n,c=tabla_nodo(q);self.base=suelo(q,tfin)
  jj=np.unique(n)
  u,x=np.divmod(jj,2048)
  pts=np.stack([x*6,N-u*6],1)
  dist,ix=cKDTree(o.raw).query(pts)
  limites,control=restringir(o);self.prueba=control
  fijo=np.isin(jj,limites)|(dist>7.72)|((o.arr[ix]<=.05)|(o.arr[ix]>=o.L-.05))
  for k in ('humedal','reserva','apoyos','navegable','firme','tren'):
   fijo|=campo[k].ravel()[jj].astype(bool)
  if hasattr(o,'fijo'):fijo|=o.fijo(jj,pts)
  self.cols=jj[~fijo];self.pts=pts[~fijo];self.w=o.agua(o.arr[ix[~fijo]])
  self.ini=tfin.ravel()[self.cols].astype(float)
  a=np.zeros((len(s),len(jj)))
  a[np.arange(len(n))[:,None],np.searchsorted(jj,n)]=c
  self.b=np.ascontiguousarray(a[:,~fijo]);self.s=s;self.d=d;self.q=q
  self.ideal=fondo(o,s,d)
 def calcular(self):
  o=self.o;s=self.s;d=self.d;z=self.ideal
  grad=abs(d)/ancho0(o,s,np.sign(d))
  c=((1.-mix(grad,.87,1.48))*.85+.15)*(.16+.84*mezcla(o,s))
  # La grava rellena entre nodos. Ningún pico de tierra debe atravesar el canal. La banda seca recompone el talud viejo.
  objetivo=z-.034*(1.-mix(grad,.87,1.6))
  b=self.b;ini=self.ini
  pref=np.maximum(self.w-.88,1.246)
  lo=np.minimum(0.,np.maximum(pref-ini,-1.47))
  hi=np.maximum(0.,np.minimum(self.w+.74-ini,1.06))
  def f(x):
   v=self.base+b@x-objetivo
   weight=c*np.where(v>0.,1.+15.*(1.-mix(grad,.65,1.28)),1.28)
   brecha=np.maximum(0.,v+objetivo-o.agua(s)+.247)*(grad<.22)*mezcla(o,s)
   return (weight*v)@v+13.*x@x+170.*brecha@brecha,2.*((weight*v+170.*brecha)@b+13.*x)
  a=minimize(f,np.zeros(len(ini)),jac=True,method='L-BFGS-B',bounds=list(zip(lo,hi)),options=dict(maxiter=420,ftol=1.e-11))
  assert a.success,a.message
  t=tfin.copy();t.ravel()[self.cols]=ini+a.x
  assert abs(suelo(self.prueba,tfin)-suelo(self.prueba,t)).max()<.00001
  return t
def dimension(o,t):
 s,d=np.meshgrid(np.arange(.033,o.L,.05),np.linspace(-3.,3.,301))
 q=o.xyz(s.ravel(),d.ravel())
 y=suelo(q,t).reshape(s.shape);nivel=o.agua(s)
 ancho=np.sum(y<nivel,0)*.02
 top0=np.abs(d)<.01
 def percent(diff):return np.round(np.percentile(diff,[0,10,50,90,100]),3)
 print(o.k,'cambios',np.sum(t!=tfin),round(float((t-tfin).min()),3),round(float((t-tfin).max()),3),'calado',percent((nivel-y)[top0]),'ancho',percent(ancho))
 cortos=(ancho<1.46)|((nivel-y)[150]<.224)
 print('estrechos',np.array([[round(s[0,j],2),round(ancho[j],2),round((nivel-y)[150,j],2)]for j in np.flatnonzero(cortos)[::15]]).tolist()[:17])
 m=ancho0(o,s,np.sign(d))
 for lado in [-1,1]:
  ir=(d*lado)>0.
  borde=np.min(np.where((y>=nivel)&ir,abs(d),4.),0)
  cerrada=(borde<.82)
  print(lado,'cerca',percent(borde),np.round(s[0,cerrada][::24],1).tolist())
  g=((nivel-y)>.03)&(abs(d)>m+.95)&ir
  print('bajo exterior',np.round(np.unique(s[g])[::50],1).tolist())
if __name__=='__main__':
 for k in (s13,s14):
  o=Curso(k);v=Excava(o);t=v.calcular();dimension(o,t)
  print('nodos',len(v.cols),np.round(np.c_[v.pts,v.ini,t.ravel()[v.cols]],2).tolist()[:4])
