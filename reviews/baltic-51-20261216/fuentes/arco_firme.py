from linderos import *
from cauce25 import gridfaces
def agrid(q,x,z):
 return np.stack([(q['z'][0,0]-z)/q['step'],(x-q['x'][0,0])/q['step']])
def eval2(q,field,x,z):
 return ndi.map_coordinates(field,agrid(q,x,z),order=1,mode='nearest')
def mx(q,r,s):return ndi.maximum_filter(q,size=2*round(r/s)+1)
def costas(d,wet,side=.20):
 step=d['step'];x0=d['x'][0,0];z0=d['z'][0,0]
 w=np.pad(wet,1)
 Z,X=np.nonzero(w[:,:-1]!=w[:,1:])
 q=np.c_[Z,X+.5]
 A=q[:,None,:]+np.array([[-.5,0],[.5,0]])
 Z,X=np.nonzero(w[:-1,:]!=w[1:,:]);q=np.c_[Z+.5,X]
 B=q[:,None,:]+np.array([[0,-.5],[0,.5]])
 # Cerramos en el perímetro alejado de la zona de intervención.
 lines=sh.get_parts(sh.line_merge(sh.multilinestrings(sh.linestrings(np.vstack([A,B])[:,:,::-1]))))
 for l in lines:
  p=(sh.get_coordinates(l)-1)*[step,-step]+[x0,z0]
  if l.length*step<.97:continue
  if lens(p[0]-p[-1])>1e-4:continue
  s=np.linspace(0,l.length*step,len(p))
  u=np.linspace(0,s[-1],len(s),endpoint=False)
  q=ndi.gaussian_filter1d(np.stack([np.interp(u,s,r)for r in p.T],axis=1),.16/step,axis=0,mode='wrap')
  q=np.concatenate([q,q[:1]])
  v=np.r_[0,np.cumsum(lens(np.diff(q,axis=0)))]
  a=np.linspace(0,v[-1],max(12,round(v[-1]/side)),endpoint=False)
  yield np.stack([np.interp(a,v,r)for r in q.T],axis=1),a[1]
def espiras(d,wet,sd,x,z,r,s,cap):
 st=d['step'];X,Z=d['x'],d['z'];R=np.hypot(X-x,Z-z)
 p=ga(sd,.128/st)
 gz,gx=np.gradient(p,st)
 init=np.zeros_like(wet)
 for a,step in costas(d,wet):
  dr=lens(a-[x,z])
  active=1.-fade((dr-r-1.)/3.)
  if not np.any(active):continue
  def evalat(q,p):return eval2(d,p,*q.T)
  n=len(a)
  # Resolver una curva cerrada de mínima curvatura, con distancia máxima a cada margen.
  pen=16.
  lap=(np.sin(np.pi*np.fft.rfftfreq(n))*2/step)**2
  h=(1./(1.+pen+.77*s*s*lap+(s**4)*3*lap**2))[:,None]
  q=a.copy();dual=q*0
  lim=evalat(a,cap)
  pad=np.minimum(.153,lim*.45)
  for t in range(52):
   w=np.fft.irfft(h*np.fft.rfft(a+pen*(q-dual),axis=0),n=n,axis=0)
   q=w+dual
   for rep in range(2):
    dist=evalat(q,p)
    bad=np.clip(dist,pad,lim)-dist
    grad=np.stack((evalat(q,gx),-evalat(q,gz)),axis=1)
    q=q+grad*(bad/np.maximum(np.sum(grad**2,axis=1),.38))[:,None]
   q=a+(q-a)*active[:,None]
   dual+=w-q
  vec=q*.06+w*.94
  gg=sh.make_valid(sh.Polygon(vec))
  sh.prepare(gg)
  init^=sh.contains_xy(gg,X,Z)
 hh=(edt(init)-edt(~init)-np.where(init,.5,-.5))*st
 return ga(hh,.215/st)
def field(k,d,extra=.0,trim=1.,freq=1.):
 x,z,r,s,b,i=tramos[k];s*=freq
 st=d['step'];X,Z=d['x'],d['z'];R=np.hypot(X-x,Z-z)
 G=d['h'];W=d['w'];wet=W>G+.008;P=d['j'];U=d['u'];pw=U>P+.008
 near=edt(~wet,return_distances=False,return_indices=True)
 w=ga(W[tuple(near)],.24/st)
 inn=edt(wet)*st;out=edt(~wet)*st
 sd=inn-out-np.where(wet,1,-1)*st*.5
 def sm(a,f):return ga(a,f/st)
 wid=sm(mx(inn,1.30,st),.6)
 limit=np.clip(.53*wid,.33,1.91)*trim
 f=espiras(d,wet,sd,x,z,r,s,limit)
 # Evitar que la intersección se estreche al unir la transición con el talud.
 n=.067*np.sin(.69*X+.32*Z)+.048*np.cos(.74*Z-.21*X)+.017*np.sin(1.63*X+.91*Z)
 f=f-.06-n*.7-extra
 f=sm(f,.45)
 # Resolver los entrantes cóncavos con una transición repartida por las dos tangentes.
 bump=np.maximum(np.minimum(f+.10,f-.98*sd+.05),0)*fade((.30-sd)/.23)
 f-=sm(mx(bump,.51,st),.77)*1.24
 w0=W[tuple(near)]
 smooth=sm(w0,.31)
 w=np.where(wet,w0,smooth)
 y=w-.243*f+.017*np.sin(1.35*X-.38*Z)*fade((-f-.21)/1.28)
 # Integrar la grava seca con el talud en vez de dejar una segunda cresta.
 transition=fade((out-.38)/1.85)
 drybase=sm(G,.43)
 target=np.minimum(y,np.maximum(w+.075,drybase+.068+.061*np.sin(.87*X+.42*Z)-.14*fade((out-1.)/.92)))
 y=y*(1-transition)+transition*target
 # La roca no debe llegar a la línea profunda del agua ni a los pies de los puentes.
 core=fade((inn-limit-.02)/.64)
 cut=.75*fade((out-1.56-.27*np.cos(X*.57+.11*Z))/1.27)
 stop=fade((R-r+3.45)/3.12)
 diminish=fade((inn-.25)/.8)
 y=y-cut
 y-=stop*(np.maximum((sd-f)*.221,0)+.33*fade((R-r+1.38)/1.21))
 y-=.072*core*diminish*fade((f-.25)/.72)
 y=np.minimum(y,np.maximum(G+.39-.15*fade((out-.16)/1.),w+.13))
 # Mantener márgenes medidos sobre el polígono real, incluidos el canal del Lemovzha y la isla del Zhelcha.
 for q in frag(x,z,2*r):
  if q.is_empty:continue
  block=sh.intersects_xy(q.buffer(.58),X,Z)
  if block.any():y-=1.4*fade(1.-edt(~block)*st/1.94)
 if k=='SUYDA':
  # Proteger pilas, el vano y su sección estrecha. Solo la boca este aguas abajo.
  y-=1.4*(1-fade((X-8434.)/2.00))
 if k=='GIRO':y-=1.28*fade((Z-8151.1)/1.51)
 if k in ('SABA','ZEST','ZHEL','GIRO'):
  # Solo material junto al agua sobre el lecho existente en el humedal. No crear un dique exterior.
  y-=fade((out-.36)/.72)*.66
 # La franja mojada gana un fondo continuo en la zona del encuentro.
 # Conservar un hilo continuo en el agua de contacto incluso en los tramos con desnivel visual.
 ep=edt(pw)*st
 keep=(ep>=np.minimum(1.48,mx(ep,1.08,st)*.66))&(ep>.18)
 if keep.any():
  dd,ii=edt(~keep,return_indices=True)
  relief=U[tuple(ii)]-.115+np.maximum(0,dd*st-.025)*.31
  y=np.minimum(y,sm(relief,.26))
 y=sm(y,.165) - .81*fade((R-r+.65)/1.30)
 return y
def fabricar(k,d,Y,propor=1.):
 x,z,r,s,b,i=tramos[k];b*=propor
 N=round((r+1.52)/b)
 u=b*np.arange(-N,N+1)
 X,Z=np.meshgrid(x+u,z+u)
 X=X+b*.118*np.sin(.86*X+.47*Z);Z=Z+b*.112*np.sin(.83*Z-.63*X)
 y=eval2(d,Y,X,Z)
 h=eval2(d,np.minimum(d['h'],d['j']),X,Z)
 bare=alturas(X,Z)
 # Construir solo las caras que ya sobresalen o son adyacentes a ellas.
 cover=ndi.binary_dilation(y>h-.035,iterations=1)
 assert not any([cover[0].any(),cover[-1].any(),cover[:,0].any(),cover[:,-1].any()])
 y=np.maximum(y,np.maximum(h-.11,bare-.062))
 y=np.minimum(y,h+np.where(cover,1.,-.052))
 p=np.c_[X.ravel(),y.ravel(),Z.ravel()]
 tri=gridfaces(*X.shape)
 tri=tri[cover.ravel()[tri].any(1)]
 return p[tri]
def sizes(q,st):
 lab,n=ndi.label(q)
 return sorted([round(float(s*st**2),2)for s in np.bincount(lab.ravel())[1:]if s*st**2>.28],reverse=True)
def evaluar(k,d,t):
 x,z,r,s,b,i=tramos[k];st=d['step'];n=len(d['x'])
 add=raster(t,x,z,st,n)
 info={}
 for a,h,w in [('v','h','w'),('f','j','u')]:
  before=d[w]>d[h]+.008;after=d[w]>np.maximum(d[h],add)+.008
  p0,ang0=peaks(d,before,[x,z],r)
  p1,ang1=peaks(d,after,[x,z],r)
  def corner(ang):return [round(float(ang.max(initial=0)),1),int((ang>45).sum())]
  def edge(wet,H):
   f=wet&~ndi.binary_erosion(wet)&(np.hypot(d['x']-x,d['z']-z)<r)
   return round(float(((d[w]-H>.096)&f).sum()*st),2)
  zz=before&~after
  info[a]=dict(p0=p0[:3],p1=p1[:3],q0=corner(ang0),q1=corner(ang1),superficie=[sizes(before,st),sizes(after,st)],suelo=round(float(zz.sum()*st*st),2),expuesto=[edge(before,d[h]),edge(after,np.maximum(d[h],add))],cambio=round(float(np.max(edt(before)[zz]*st,initial=0)),2))
 u=np.maximum(add,d['h']);gg=np.hypot(*np.gradient(u,st));q=gg[add>d['h']]
 info['subida']=round(float((u-d['h']).max()),2)
 info['p99']=round(float(np.percentile(q,99)),2)if len(q) else 0
 info['caras']=len(t)
 return info
def ver(k,j):
 h=j['v'];split='!' if any(len(j[a]['superficie'][0])!=len(j[a]['superficie'][1])for a in ('v','f'))else ''
 print(k,split,j['caras'],*h['q0'],'->',*h['q1'],h['suelo'],h['cambio'],j['subida'],j['p99'],*h['expuesto'],flush=True)
def make(k,d):
 return fabricar(k,d,field(k,d,freq=1.36),1.14)
def lot(root,ks):
 root.mkdir(parents=True,exist_ok=True)
 acc={}
 for k in ks:
  d=region(k)
  t=make(k,d)
  a=evaluar(k,d,t);ver(k,a)
  np.save(root/(k+'.npy'),t)
  acc[k]=a
 save(root/'informe.json',acc)
if __name__=='__main__':lot(D/sys.argv[1],sys.argv[2:]or list(tramos))
