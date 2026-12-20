from codosP import *
from scipy.interpolate import CubicSpline
from curso25 import gridfaces
def matiz(X,Z):
 return .019*np.sin(.95*X-.81*Z)+.014*np.cos(1.34*Z+.51*X)+.007*np.cos(2.17*X-1.10*Z)
def banda(k,d,amt=0.):
 X,Z,F,G,J=(d[j]for j in ('x','z','t','h','j'));st=d['step']
 wet=d['w']>G+.008
 near=edt(~wet,return_distances=False,return_indices=True)
 a=edt(~wet)*st;inside=edt(wet)*st;dry=a-inside
 sm=lambda q,v:ndi.gaussian_filter(q,v/st)
 W=sm(d['w'][tuple(near)],.135)
 m=matiz(X,Z)
 if k=='arriba':
  h=CubicSpline([12212.1,12212.79,12213.68,12214.28,12215.2,12216.2,12217.6,12218.5,12219.6,12221.],
                [8169.1,8170.24,8170.66,8170.802,8171.025,8170.775,8170.425,8170.34,8170.035,8169.58])
  side=h(np.clip(X,12212.1,12221.))-Z+amt
  w=fade((X-12212.35)/1.53)*fade((12220.28-X)/1.54)
  w*=fade((Z-8165.68-m*9.)/2.46)
  target=W-.008+side*(.244+np.clip(m,-.009,.014))+.011*np.sin(.31*X-.97*Z)
  slope=fade((side-.28)/1.01)
  shelf=sm(np.maximum(G,F),.73)+.071
  base=W+.175+np.maximum(0.,side-1.2)*.027+m
  high=np.minimum(np.maximum(shelf,base),W+.323+1.23*m)
  Y=target*(1.-slope)+high*slope
  Y=np.minimum(Y,sm(G,.49)+.435)
  Y-=.21*fade((-side-.19)/.34)
  Y=np.where(side>=-.8,Y,F-.2)
  Y=F+(Y-F)*w-.205*(1.-w)
  Y=np.maximum(Y,np.minimum(W+.259,sm(G,.63)+.079)*1.-.52*(1-w)-.64*(1-fade((side-.12)/.77)))
  # Límite local de pendiente para casar el estrechamiento con la playa seca que ya existe.
  drv=np.maximum(G,Y)
  for _ in range(round(1.17/st)):
   c=ndi.maximum_filter(drv,footprint=np.array([[False,True,False],[True,True,True],[False,True,False]]))
   v=ndi.maximum_filter(drv,size=3)
   drv=np.maximum(np.maximum(c-st*.304,v-st*.304*1.414),drv)
  blend=fade((X-12211.81)/1.27)*fade((12220.27-X)/1.41)*fade((Z-8164.8)/2.31)*fade((side+.03)/.49)*fade((4.64-side)/1.19)
  y1=sm(drv,.22)+.04
  mod=fade((side+.018)/1.07)*fade((X-12211.81)/1.27)*fade((12220.27-X)/1.41)*fade((Z-8164.8)/2.31)*fade((4.64-side)/1.19)
  Y=np.maximum(Y,Y+(y1-Y)*mod)
  far=sm(np.maximum(G,Y),.291)+.075
  Y=np.maximum(Y,Y+(far-Y)*.83*mod)
  Y=np.minimum(Y,target+.56*fade((side+.18)/1.16)+.123)
  Y=np.minimum(Y,W-.008+side*.388+.076+fade((.03-side)/.2)*.13)
  Y=np.where(side>=-.6,Y,G-.159)
  # Extender el pie del talud en la parte seca de la antigua junta.
  blend=fade((X-12211.88)/1.52)*fade((12220.28-X)/1.54)*fade((Z-8163.5)/2.18)*fade((side-.025)/.78)*fade((6.72-side)/1.94)
  base=np.maximum(G,Y)
  base=sm(base,.36)+.047+m*.23
  Y=np.maximum(Y,base*blend+(1.-blend)*(G-.119))
  Y=np.where(side>=-.6,Y,G-.159)
 else:
  # Enlace entre las dos tangentes reales con coordenadas a 45 grados.
  u=X-12163.235;v=Z-8140.765
  a=u+v;b=v-u
  width=1.61+amt
  r=np.minimum(1.,np.abs(a)/width)
  line=.087-(.325-amt*.24)*a*a-.027*a*a*a*a
  side=(line-b)/1.414
  w=fade((X-12162.12)/.41)*fade((12164.79-X)/.49)*fade((Z-8139.18)/.5)*fade((8141.738-Z)/.37)
  target=W-.018+.308*side-.055*side*side+.004*np.cos(1.8*Z+.5*X)
  w*=1.-fade((side-.24)/.78)
  Y=target*w+(1.-w)*(G-.041)
  Y=np.minimum(Y,sm(G,.255)+.114)
  Y=np.where(side>-.35,Y,G-.114)
  Y=np.minimum(G+.287,Y)
  Y=np.where((side>-.41)&(side<1.14),Y,G-.122)
 return Y
def cubre(k,d,Y,st=None):
 x,z,L=spots[k];sm=k=='abajo'
 b=st or (.103 if sm else .201)
 N=round((L*.5-.4)/b)
 u=b*np.arange(-N,N+1)
 X,Z=np.meshgrid(x+u,z+u)
 X=X+b*.118*np.sin(.81*X+Z);Z=Z+b*.111*np.cos(.83*X-.55*Z)
 evalat=lambda a:medio.eval2(d,a,X,Z)
 y=evalat(Y);G=evalat(d['h']);J=evalat(d['j']);F=alturas(X,Z)
 cover=ndi.binary_dilation(y>G+.002,iterations=1)
 assert not any([cover[0].any(),cover[-1].any(),cover[:,0].any(),cover[:,-1].any()])
 y=np.maximum(y,np.maximum(np.minimum(G,J)-.127,F-.096))
 y=np.minimum(y,G+np.where(cover,.624,-.065))
 p=np.c_[X.ravel(),y.ravel(),Z.ravel()]
 tri=gridfaces(*X.shape)
 tri=tri[cover.ravel()[tri].any(1)]
 return p[tri]
def califica(k,d,t):
 x,z,l=spots[k];st=d['step']
 buf=raster(t,x,z,st,len(d['x']))
 X,Z,G,J=(d[j] for j in ('x','z','h','j'))
 up=np.maximum(G,buf)
 diff=up-G
 check=belts(d)
 extra=[s for s,q in check.items() if q.any()and np.max(diff[q])>.0001]
 loc=(12215.53,8170.)if k=='arriba'else (12163.27,8140.69)
 roi=np.hypot(X-loc[0],Z-loc[1])<(4.48 if k=='arriba'else 2.45)
 print('t',len(t),'rango',np.round([t.min((0,1)),t.max((0,1))],2).tolist(),'alza',round(diff.max(),3),'lim',extra)
 for c,u in [('w','h'),('u','j')]:
  wet=d[c]>d[u]+.008
  H=np.maximum(d[u],buf)
  now=d[c]>H+.008
  q=peaks(d,now,loc,3.54 if k=='arriba'else 1.82,1.08)[0][:2]
  print(c,'retira',round(st**2*(wet^now).sum(),2),'giro',q,'trozos',moderno.sizes(now,st)[:3])
  if c=='w':
   slope=np.hypot(*np.gradient(H,st))
   j=np.argmax(slope*roi*(~now)*(diff>.0004))
   print('max seco',np.round([slope.ravel()[j],X.ravel()[j],Z.ravel()[j]],3),np.round(np.percentile(slope[roi&~now],[95,99]),3))
 return up
if __name__=='__main__':
 fijar()
 for k in spots:
  d=zona(k)
  for m in ((0.,.062)if k=='arriba'else (0.,.16)):
   a=cubre(k,d,banda(k,d,m))
   califica(k,d,a)
