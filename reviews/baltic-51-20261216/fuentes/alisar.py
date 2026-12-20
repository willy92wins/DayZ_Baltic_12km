from linderos import *
from cauce25 import gridfaces
def agrid(q,x,z):
 return np.stack([(q['z'][0,0]-z)/q['step'],(x-q['x'][0,0])/q['step']])
def eval2(q,field,x,z):
 return ndi.map_coordinates(field,agrid(q,x,z),order=1,mode='nearest')
def mx(q,r,s):return ndi.maximum_filter(q,size=2*round(r/s)+1)
def field(k,d,extra=.0,trim=1.,freq=1.):
 x,z,r,s,b,i=tramos[k];s*=freq
 st=d['step'];X,Z=d['x'],d['z'];R=np.hypot(X-x,Z-z)
 G=d['h'];W=d['w'];wet=W>G+.008;P=d['j'];U=d['u'];pw=U>P+.008
 near=edt(~wet,return_distances=False,return_indices=True)
 w=ga(W[tuple(near)],.24/st)
 inn=edt(wet)*st;out=edt(~wet)*st
 sd=inn-out-np.where(wet,1,-1)*st*.5
 def sm(a,f):return ga(a,f/st)
 e=sm(sd,s)
 a=sm(np.maximum(0,(e-.88*sd)),.20)
 # Cubrir el saliente seco sin invadir el interior de la corriente.
 excess=np.maximum(0,np.where(~wet,e,-4.))
 fix=sm(mx(excess,1.31,st),.76)*1.17
 fix=np.maximum(fix,sm(mx(excess,.38,st),.25))
 n=.076*np.sin(.69*X+.32*Z)+.058*np.cos(.74*Z-.21*X)+.027*np.sin(1.63*X+.91*Z)
 wid=sm(mx(inn,1.95,st),.65)
 # Compensar la difusión de la orilla contraria en arroyos estrechos.
 delta=np.clip(sm(inn,.30)-e-.26,0,1.22)
 limit=np.clip(.37*wid,.19,1.70)*trim
 f=e-fix-.136-.048*sm((w-G).clip(0,1),.3)-n-extra
 f=np.maximum(f,sd-limit)
 # En un extremo de agua agudo permitir el retroceso longitudinal sin sellar su centro.
 f=sm(f,.265)
 # Reducir solo en el lecho existente. Cubrir también la rotura cuando la lámina acaba en un canto vertical.
 y=w-.225*f+.017*np.sin(1.35*X-.38*Z)*fade((-f-.21)/1.28)
 # Integrar la grava seca con el talud en vez de dejar una segunda cresta.
 transition=fade((out-.38)/1.85)
 drybase=sm(G,.43)
 target=np.minimum(y,np.maximum(w+.075,drybase+.068+.061*np.sin(.87*X+.42*Z)-.14*fade((out-1.)/.92)))
 y=y*(1-transition)+transition*target
 # La roca no debe llegar a la línea profunda del agua ni a los pies de los puentes.
 core=fade((inn-limit-.02)/.64)
 cut=1.35*fade((out-1.42-.27*np.cos(X*.57+.11*Z))/1.04)
 stop=fade((R-r+3.45)/3.12)
 diminish=fade((inn-.25)/.8)
 y=y-cut
 y-=stop*(.39+.72*fade((R-r+1.69)/1.62))
 y-=.20*core*diminish
 y=np.minimum(y,np.maximum(G+.36-.15*fade((out-.16)/1.),w-.42))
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
 y=sm(y,.109)
 return y
def fabricar(k,d,Y,propor=1.):
 x,z,r,s,b,i=tramos[k];b*=propor
 N=round((r+.9)/b)
 u=b*np.arange(-N,N+1)
 X,Z=np.meshgrid(x+u,z+u)
 X=X+b*.118*np.sin(.86*X+.47*Z);Z=Z+b*.112*np.sin(.83*Z-.63*X)
 y=eval2(d,Y,X,Z)
 h=eval2(d,np.minimum(d['h'],d['j']),X,Z)
 bare=alturas(X,Z)
 # Construir solo las caras que ya sobresalen o son adyacentes a ellas.
 cover=ndi.binary_dilation(y>h-.035,iterations=1)
 assert not any([cover[0].any(),cover[-1].any(),cover[:,0].any(),cover[:,-1].any()])
 y=np.maximum(y,np.minimum(h-.06,bare-.028))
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
 return fabricar(k,d,field(k,d))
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
