from tMapa import *
from sOrilla import estado,simplificaP
from sBLecho import prueba_rapida
focusT={'ZS':(1405.95,1119.95,9.),'ZT':(1417.53,1138.68,9.),'ZP':(1430.7,1151.42,8.5),'SB':(5971.0,4486.05,14.),'SA':(5976.5,4485.88,8.),'K':(5879.4,1235.3,25.),
'KR':(5891.,1226.,15.),'KD':(5899.3,1222.2,12.),'TI':(11265.8,6546.2,16.),'TC':(11298.32,6582.3,12.)}
@lru_cache(9)
def estadoT(k,step=.034,func=comp):
 x,z,L=focusT[k]
 a=extras(x,z,L*.5+.7)
 n=int(np.ceil(L/step/2))*2+1
 d=scene(x,z,L,n,func,a);d.update(centro=[x,z],L=L,guard=defend(x,z,L*.75+2.))
 return d
def baseT(k,step=.080):
 d=estadoT(k,step)
 X,Z,W,G,J,U,T0,wet,real,s,lv,sd,F=estado(d)
 x0,z0,L=focusT[k];x=X-x0;z=Z-z0
 def b(m,r):return ndi.gaussian_filter(m,r/s)
 return d,X,Z,W,G,J,U,T0,wet,real,s,lv,sd,F,x,z,b
def general(k,ss,extra,step=.085):
 d,X,Z,W,G,J,U,T0,wet,real,s,lv,sd,F,x,z,b=baseT(k,step)
 H=np.maximum(F,b(F,ss)+extra)
 if k in ('ZS','ZT'):
  r=np.hypot(x,z)
  zone=1.-fade((r-1.42)/1.44)
  # Los dos salientes están en el interior de las curvas. Ensanchar las transiciones
  # sin crecer hacia el eje ni alterar la playa de la orilla opuesta.
  gate=.119
  H=np.minimum(H,lv+.093)
  side=fade((x-z+.76)/.67)
  zone*=side
  # Ceder terreno al fondo al pasar la zona de arena.
  zone*=fade((F-lv+gate+.077)/.145)
 elif k=='SB':
  zone=(1.-fade((np.abs(x)-3.4)/2.12))*(1.-fade((abs(z)-1.21)/1.37))
  zone*=fade((F-lv+.167)/.115)
 elif k=='ZP' or k=='SA' or k=='TC':
  zone=1.-fade((np.hypot(x,z)-1.12)/1.17)
  zone*=fade((F-lv+.19)/.12)
  H=np.minimum(H,lv+.069)
 else:raise KeyError(k)
 q=F-.077+(H-F+.077)*zone
 t=simplificaP(d,q)
 keep=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,1]!=0.
 return t[keep]
def calcular(k,t,st=.037):
 d=estadoT(k,st)
 x,z,L=focusT[k]
 g=raster(t,x,z,d['step'],len(d['x']))
 sl=lambda t:np.hypot(*np.gradient(t,d['step']))
 out=[]
 for p,r in [('w','h'),('u','j')]:
  a=d[p]>d[r]+.008;b=d[p]>np.maximum(d[r],g)+.008
  area=float((a!=b).sum()*d['step']**2)
  near=np.hypot(d['x']-x,d['z']-z)<(L*.33 if k=='SB'else 2.45)
  alpha=[]
  for who in [a,b]:
   sites=contours(d,who,1.08)
   sites=sites[np.max(abs(sites[:,:2]-[x,z]),1)<(L*.33 if k=='SB'else 2.45)]
   alpha.append(round(float(sites[:,2].max(initial=0.)),1))
  height=np.maximum(g,d[r]);change=height-d[r]
  pp=sl(d[r]);ss=sl(height)
  out.append([round(area,3),*alpha,round(float(np.max(ss*near)),3),round(float(np.max(ss*(change>.001))),3)])
 assert not sh.intersects(d['guard'],sh.polygons(t[:,:,::2])).any()
 return out
if __name__=='__main__':
 cambios()
 for k in sys.argv[1:]:
  for ss,h in [(.41,.037),(.57,.049),(.78,.057),(.95,.067),(.935,.096),(.74,.124)]:
   t=general(k,ss,h)
   print(k,ss,h,len(t),calcular(k,t),flush=True)
