from obraC4 import *
from campo import fade
from curso25 import gridfaces
from trias import py,points
parcelas['COMUNA']=(9126.,10345.,66.)
parcelas['A12W']=(10051.,8351.,72.)
parcelas['A12E']=(10095.,8359.,42.)
def fields(k,d):
 x,z,L=parcelas[k];X,Z=d['x'],d['z'];W=d['near'];st=d['step']
 C=d['via'];F=d['t'];H=d['top'];D0=d['d'];on=C>0
 # Definir el arranque en el propio borde visto de la carretera. La superficie queda por debajo de la losa.
 smooth=lambda u,t:ndi.gaussian_filter(u,t/st,mode='nearest')
 A=.054*np.cos(.53*X-.31*Z)+.048*np.sin(.89*Z+.66*X)+.013*np.sin(1.02*X+.83*Z)
 small=k=='COMUNA';west=k=='A12W'
 dist=smooth(D0,.21)
 crest= .065 if small else .122
 bar=smooth(W,.34)
 pad=.26 if small else .32
 grad=np.clip(.49+.086*np.sin(.21*X+.316*Z)+.061*np.cos(.25*Z-.296*X)+A,.39,.69)
 if west:grad+=.075
 r=np.maximum(0.,dist-pad-.66*A)
 slope=(r-.29*(1.-np.exp(-r/.29)))
 ys=bar-crest-.032*dist-grad*slope+A*fade((dist-.34)/1.20)
 B=smooth(ys,.16 if small else .28)
 # Integrar el relleno con el arcén existente cerca del arranque y evitar hendiduras en el talón.
 Y=.32*ys+.68*B
 Y=np.minimum(Y,W-(.059 if small else .096))
 diff=Y-F
 # Respetar los vanos y el corte hidráulico bajo ambos puentes. La capa termina enterrada.
 if small:
  atten=fade((X-9106.)/5.6)*fade((9152.-X)/3.5)*fade((Z-10326.)/5.4)*fade((10371.-Z)/4.3)
  # Extremo del puente y la cauce del Ojta.
  atten*=1.-fade((np.abs(X-9119.)+np.abs(Z-10338.)-49.)/5.)
 elif west:
  atten=fade((X-10040.3-A*3.)/10.7)*fade((10073.1-X)/3.8)*fade((Z-8325.)/8.5)*fade((8381.-Z)/5.)
  # Las dos piezas de Tosna acaban a lados opuestos del cauce.
  atten*=1.-fade((X-10059.5)/11.)*fade((Z-8345.)/6.)
 else:
  atten=fade((X-10080.34-A*1.6)/6.7)*fade((10110.-X)/3.)*fade((Z-8347.)/4.2)*fade((8374.-Z)/3.)
 if d['water'].any():
  away=edt(~d['water'])*st
  atten*=fade((away-.94)/4.3)
 # Evitar adelgazar en exceso el calce bajo una raíz, o alcanzarla con grava nueva.
 P=np.array([p['actual'][::2]for p in d['plants']])
 T=np.full_like(X,12.)
 for p in P:
  if ((abs(p[0]-x)>L*.49)or(abs(p[1]-z)>L*.49)):continue
  if medio.eval2(d,diff*atten,[p[0]],[p[1]])[0]<-.46:continue
  T=np.minimum(T,np.hypot(X-p[0],Z-p[1]))
 cap=np.maximum(0,(T-.47)*.44)
 diff=np.minimum(diff,cap)
 Y=F+diff*atten-.26*(1.-atten)
 # Prolongar el talud manteniendo un límite de pendiente desde la grava ya construida.
 if not small:
  env=np.maximum(Y,H)
  for _ in range(round(4.0/st)):
   c=ndi.maximum_filter(env,footprint=np.array([[False,True,False],[True,True,True],[False,True,False]]))
   v=ndi.maximum_filter(env,size=3)
   env=np.maximum(np.maximum(c-st*.64,v-st*.64*1.414),env)
  smoothcap=np.minimum(np.minimum(smooth(env,.32)+.054,bar-.139),F+cap)
  ratio=fade((T-.72)/1.1)*atten*fade((dist-.15)/1.14)
  Y=np.maximum(Y,F+(smoothcap-F)*ratio-.18*(1-ratio))
  bl=fade((10068.73-X)/4.21)if west else fade((X-10085.36)/4.45)
  Y=F+(Y-F)*bl-.186*(1.-bl)
 Y=np.maximum(F-.27,Y)
 return Y
def shell0(k,d,Y,b):
 x,z,L=parcelas[k];nc=int(np.floor((L-1.2)/2/b))
 u=np.arange(-nc,nc+1)*b
 X,Z=np.meshgrid(x+u,z+u)
 X=X+b*.147*np.sin(.47*X+.86*Z);Z=Z+b*.121*np.cos(.69*X-.72*Z)
 f=lambda field:medio.eval2(d,field,X,Z)
 y=f(Y);F=alturas(X,Z);H=f(d['top'])
 q=np.stack((X,Z),axis=-1)
 road=f(d['near']);ds=f(d['d'])
 y=np.minimum(y,road-(.060 if k=='COMUNA'else .113))
 # Dejar una unión a nivel bajo el canto, sin duplicar la superficie de rodadura.
 sel=(y>H+.015)
 use=ndi.binary_dilation(sel,iterations=1)
 assert not any([use[0].any(),use[-1].any(),use[:,0].any(),use[:,-1].any()])
 y=np.where(use,y,np.minimum(y,F-.085))

 y=np.maximum(y,F-.125)
 y=np.minimum(y,road-(.063 if k=='COMUNA'else .117))
 y=np.where(ds>2*b,y,np.minimum(y,road-(.067 if k=='COMUNA'else .117)))
 # No permitir que el talud quede colgado sobre la línea del agua en los muros de los estribos.
 tri=gridfaces(*X.shape)
 tri=tri[use.ravel()[tri].any(1)]
 p=np.c_[X.ravel(),y.ravel(),Z.ravel()]
 return p[tri]
def inspect0(k,d,t,ser='w7'):
 x,z,L=parcelas[k];st=d['step']
 g=raster(t,x,z,st,len(d['x']));G=d['top']
 H=np.maximum(G,g);dif=H-G;change=dif>.025
 C=d['via'];edges=(d['d']>0)&(d['d']<.18);W=d['near']
 high=g[C>0]-C[C>0]
 lev=H-d['t'];slope=np.hypot(*np.gradient(H,st))
 print(k,len(t),'area',round(float(st**2*change.sum()),1),'sobre',np.round([high.max(),(H-G).max(),(dif[d['water']]).max(initial=0.)],3),'pdt',np.round(np.percentile(slope[change&(d['d']>.21)],[50,95,99,100]),2))
 print('desnivel',np.round([np.percentile((W-u)[edges],[50,90,99,100])for u in [G,H]],2).tolist())
 xz=np.array([p['actual'][::2]for p in d['plants']])
 i=medio.eval2(d,dif,*xz.T)
 print('raíces',np.sum(i>.04),[(p['id'],round(float(dy),2))for p,dy in zip(d['plants'],i)if dy>.04][:19])
 planta(k,d,g,ser)
 active=change&(d['d']>.21)
 rows=sorted(np.argwhere((slope==ndi.maximum_filter(slope,size=19))&active).tolist(),key=lambda q:-slope[tuple(q)])[:5]
 print('alto',[[round(float(u[tuple(q)]),2)for u in (d['x'],d['z'],H,G,d['t'],slope,g)]for q in rows])
 j0=(active)&(slope>1.3)
 if j0.any():
  print('picos',j0.sum(),np.round(np.percentile(np.stack([d['x'],d['z'],dif,g-d['t'],d['d'],slope],axis=-1)[j0],[0,50,100],axis=0),2))
 return g
def build(k):
 aplicar();b={'COMUNA':.517,'A12E':.563,'A12W':.598}[k]
 d=obra(k,round(parcelas[k][2]/.136))
 y=fields(k,d);t=shell0(k,d,y,b)
 inspect0(k,d,t)
if __name__=='__main__':
 for k in ('COMUNA','A12E','A12W'):build(k)
