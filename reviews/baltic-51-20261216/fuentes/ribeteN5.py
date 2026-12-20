from giroN3 import *
import shapely as sh
def bank(k,d):
 x,z,r,s,b,i=areaN[k];X,Z=d['x'],d['z'];G=d['h'];J=d['j'];F=d['t'];t=d['step']
 wet=d['w']>G+.008
 near=edt(~wet,return_distances=False,return_indices=True)
 a=edt(~wet)*t;inside=edt(wet)*t
 b0=edt(d['u']>J+.008)*t
 sm=lambda q,v:ga(q,v/t)
 W=sm(d['w'][tuple(near)],.12)
 dry=a-inside
 m=.12*np.sin(1.74*X+.56*Z)+.164*np.sin(.94*X-1.6*Z)+.066*np.sin(.1*X+3.46*Z)
 f=.36*np.cos(.79*X+.43*Z)+.14*np.sin(1.55*Z-.52*X)
 edge=sm(dry,.22)
 if k=='ZHEL':
  # Redondear el hombro bajo del lóbulo oriental hasta encontrar terreno natural.
  uv=np.hypot((X-1432.98)/4.43,(Z-1154.77-f*.47)/2.75)
  w=fade((1.-uv)/.44)*(1.-fade((a-1.35-m)/1.07))
  y=W+.032+.137*edge+.031*m+.031*f
  alt=sm(G,.42)+.048+.036*m
  Y=np.minimum(y+.025,alt+.022)
  Y=np.maximum(G+.031+.044*m,Y)
  Y=np.minimum(G+.105,Y)
 elif k=='SABA':
  # Unión seca al fondo de la ensenada y playa de grava. Se mantiene la cota del humedal.
  uv=np.hypot((X-5971.25)/8.45,(Z-4485.07-m*.56)/2.57)
  w=fade((1.-uv)/.30)*(1.-fade((a-1.48-m)/.97))
  smooth=sm(G,.50)
  Y=np.maximum(G+.036+m*.042,np.minimum(W+.032+.234*edge+.036*m+.039*f,smooth+.055))
  Y=np.minimum(G+.086,Y)
 elif k=='SUYDA':
  # La luz de las vigas se mide en el ODOL. La lámina y los apoyos quedan como están.
  w=fade((X-8422.21)/2.71)*fade((8439.25-X)/2.02)*fade((3.72-G)/.46)
  w*=1.-fade((a-1.23-m)/1.09)
  # Extender el pie del talud hasta el apoyo natural en lugar de un caballón de sección constante.
  level=sm(W,.34)+.046+.12*np.maximum(0.,edge)+.056*f+.054*m
  upper=sm(G,.42)+.077
  Y=np.maximum(G+.024+m*.03,np.minimum(np.maximum(upper,level),W+.080+.192*edge+.12*m+.055*f))
  Y=np.minimum(Y,np.minimum(3.485,G+.284))
 else:raise ValueError(k)
 # La geometría común debe cubrir la junta por su parte seca, evitando restar sección de paso.
 taper=fade((edge+.08)/.51)
 H=G+(Y-G)*w*taper-.20*(1-w)**2-.15*(1-taper)**2
 H=np.minimum(H,sm(G,.21)+.16)
 H=np.minimum(H,.48+G)
 H-=.42*fade((inside-.008)/.18)+.31*fade((b0-.014)/.32)
 for v in frag(x,z,2*r):
  if v.is_empty:continue
  block=sh.intersects_xy(v.buffer(.67),X,Z)
  H-=.42*fade((.80-edt(~block)*t)/.50)
 if k=='SUYDA':
  # Redondear el quiebro del fondo. La cara del lado contrario y el portante superior no cambian.
  from scipy.interpolate import CubicSpline
  # Tangentes aguas arriba y abajo ligadas al ancho y cota de la boca existente.
  fq=CubicSpline([8432.4,8433.,8434.,8435.,8436.,8436.83,8437.70,8438.8,8439.4],
          [7559.29,7558.715,7557.682,7556.552,7555.693,7555.305,7555.168,7555.246,7555.345])
  fx=fq(X.clip(8432.4,8439.4));da=Z-fx
  land0=fade((X-8431.8)/1.09)*fade((8439.87-X)/.81)
  candidate=sm(W,.23)-.012+.223*da-.32*fade((da-.47)/1.04)
  candidate-=.68*fade((da-1.10)/.39)+.56*(1.-land0)
  candidate=np.minimum(candidate,sm(G,.36)+.18)
  H=np.maximum(H,np.where((abs(da)<1.55)&(land0>.01),candidate,-90.))
  # Variar la transición bajo el tablero a ambos lados de la entrada, dejando libre la sección estrecha.
  dxx=X-8426.88;dzz=Z-7562.43
  mid=.72*(dxx-dzz);side=.694*(dzz+dxx)
  grad=.038*np.sin(mid*1.04)+.034*np.sin(mid*.53+.75)
  n0=np.maximum(.0,grad*np.sign(side))
  extra=sm(W,.22)+.138*sm(dry,.12)+n0-.024
  extra-=.48*fade((np.abs(mid-.54)-3.5)/1.44)+.43*fade((abs(side)-.66)/.71)
  extra=np.minimum(extra,G+.034)
  extra-=.29*fade((b0-.008)/.18)+.24*fade((inside-.008)/.2)
  H=np.maximum(H,np.where((abs(mid-.54)<=4.83)&(abs(side)<1.17),extra,-90.))
 return H
def pack(k,d,Y,scale=1.):
 x,z,r,s,b,i=areaN[k];b*=scale*(1.014 if k=='SUYDA'else .912);N=round((r+2.68)/b)
 u=b*np.arange(-N,N+1)
 X,Z=np.meshgrid(x+u,z+u)
 X=X+b*.187*np.sin(.86*X+.47*Z);Z=Z+b*.154*np.sin(.83*Z-.63*X)
 evalat=lambda a:medio.eval2(d,a,X,Z)
 y=evalat(Y);G=evalat(d['h']);J=evalat(d['j'])
 F=alturas(X,Z)
 cover=ndi.binary_dilation(y>G+.001,iterations=1)
 assert not any([cover[0].any(),cover[-1].any(),cover[:,0].any(),cover[:,-1].any()])
 y=np.maximum(y,np.maximum(np.minimum(G,J)-.156,F-.102))
 y=np.minimum(y,G+np.where(cover,.62,-.062))
 p=np.c_[X.ravel(),y.ravel(),Z.ravel()]
 tri=gridfaces(*X.shape)
 tri=tri[cover.ravel()[tri].any(1)]
 return p[tri]
def inspect(k,d,t):
 x,z,r,s,b,i=areaN[k];tramos[k]=areaN[k];st=d['step']
 print(k,'n',len(t),'lims',np.round([t.min((0,1)),t.max((0,1))],2).tolist())
 q=moderno.evaluar(k,d,t)
 print('delta',*[q[a]['suelo']for a in ('v','f')],'mov',q['v']['cambio'],'p99',q['p99'],'sube',q['subida'],'pico',q['v']['p1'][:2],flush=True)
 a=moderno.raster(t,x,z,st,len(d['x']))
 for j,v in enumerate(frag(x,z,2*r)):
  if not v.is_empty:print('restriccion',j,v.distance(sh.union_all(sh.polygons(t[:,:,::2]))))
 print('nueva cobertura',round(np.sum(a>d['h']+.005)*st**2,2),'cotas contacto +',round(float((a-d['j']).max()),3),'zona',round(float(np.sum((a>d['h']+.002)&(d['g']<d['t']))*st**2),2))
def study(k):
 d=sitio(k,.064)
 Y=bank(k,d)
 t=pack(k,d,Y)
 inspect(k,d,t)
if __name__=='__main__':
 aplicar()
 study('SUYDA')
