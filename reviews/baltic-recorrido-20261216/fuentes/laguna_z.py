from lupa_y import *
from geometria import xyz
ORE=16821310
LAG=16821152
def suavizar():
 T=np.load(D/'ribazos/relieve.npy');S=T.copy()
 # Ensanchar el lecho en los vértices interiores de la huella de agua. Ningún pie en el corredor.
 for x,z,h in [(8226,6690,3.664),(8232,6696,2.31),(8244,6702,2.36),(8256,6708,2.15),(8256,6714,2.41),(8232,6690,4.56),(8238,6696,3.64),(8244,6696,4.34),(8250,6702,3.65),(8256,6702,4.22),(8226,6702,3.67),(8232,6708,4.16),(8238,6708,3.65),(8244,6714,4.83),(8250,6714,3.65),(8256,6720,4.36),(8220,6702,3.626)]:
  assert not any(m[where(x,z)]for m in M.values())
  S[where(x,z)]=min(S[where(x,z)],h)
 # Lado exterior de la laguna, quitar la entalladura seca frente al agua.
 for x,z,h in [(8046,7980,6.17),(8046,7986,4.64),(8052,7986,6.72),(8040,7980,6.28),(8046,7974,8.48)]:
  assert not barreras()[where(x,z)]
  S[where(x,z)]=h
 # Apoyos cotejados con las dos caras de ambos estribos, visual y física.
 feet=[]
 for i in [19400221,19400222]:
  p=pose(i)
  for j in [0,3]:
   v=np.asarray([xyz(q)for q in odol(i).lods[j].vertices])@p[:3]+p[3]
   v=v[v[:,1]<7.24]
   assert len(v)>0
   low,high=v[:,::2].min(0),v[:,::2].max(0)
   x,z=np.meshgrid(*[np.linspace(a-.5,b+.5,60)for a,b in zip(low,high)])
   bound=sh.convex_hull(sh.multipoints(v[:,::2])).buffer(.65)
   ok=sh.contains_xy(bound,x,z)
   assert ok.any() and np.array_equal(suelo(S,x[ok],z[ok]),suelo(T,x[ok],z[ok])),(i,j,low,high)
   feet.append([i,j,low.tolist(),high.tolist()])
 # Todos los bordes exteriores en la región afectada y todos los árboles.
 for x,z,r in [(8235,6702,48),(8046,7986,28)]:
  for k in ['vista','agua']:
   t=zonaT(k,x,z,r+15)
   f=sh.union_all(sh.polygons(t[:,:,::2]))
   a=sh.get_coordinates(sh.segmentize(f.boundary,.10))
   a=a[np.max(abs(a-[x,z]),1)<r]
   w=lamina(t,a)
   d=suelo(S,*a.T)-np.minimum(suelo(T,*a.T),w+.094)
   assert d.min()>-.00003,(x,z,k,d.min(),a[d.argmin()])
   if x==8046:
    a=sh.box(8040,7974,8052,7992).intersection(f)
    print("solape de huella",a.area)
  print('contorno',x,z,'ok')
 p=np.load(a0/'proteger.npy');a,b,c=p.T
 v=suelo(S,a,c)-np.minimum(suelo(T,a,c),b+.078)
 assert v.min()>-.00003,(p[v.argmin()],v.min())
 iy,jx=np.nonzero(S!=T)
 print('ajustes',len(iy),'cambios',np.round([np.min(S-T),np.max(S-T)],3))
 save(D/'apoyos_y.json',dict(pies=feet,nodos=[[int(6*j),int(12282-6*i),float(T[i,j]),float(S[i,j])]for i,j in zip(iy,jx)]))
 return S
def fra(T,x,z,r,st,cat=None,ids=[]):
 n=int(r/st);d=np.arange(-n,n+1)*st;xx,zz=np.meshgrid(x+d,z-d)
 soil=suelo(T,xx,zz);init=suelo(G0,xx,zz)
 w=raster(zonaT("vista",x,z,r+1),x,z,st,len(xx))
 t,ii=zonaT('gravaV',x,z,r+1,True)
 g0=raster(t,x,z,st,len(xx));g=g0
 if ids:
  g=raster(np.vstack([t[~np.isin(ii,ids)]]+[cat[i]['gravaV']for i in ids]),x,z,st,len(xx))
 l=w[tuple(edt(w<-60,return_distances=False,return_indices=True))]
 return xx,zz,soil,w,np.maximum(soil,g),np.maximum(init,g0),ga(l,1./st)
def capaY(x,z,base,objetivo,j=3):
 x,z,base,objetivo=[t[::j,::j]for t in (x,z,base,objetivo)]
 v=np.stack([x,objetivo,z],2).reshape(-1,3)
 ix=np.asarray(st31.strip_faces(*x.shape));raw=v[ix]
 dif=(objetivo-base).ravel()[ix];valid=(dif.max(1)>-.127)&(dif.mean(1)>-.158)
 out=raw[valid];assert 0<len(out)<5100,len(out)
 return out
def crear(i,T):
 x,z,r=(8234,6700,40) if i==ORE else (8040,7987,27)
 st=.23 if i==ORE else .17
 X,Z,s,w,t,b,l=fra(T,x,z,r,st)
 wet=(w>t);orig=(w>b)
 D0=edt(orig)*st;D1=edt(wet)*st;df=edt(~wet)*st
 sec=np.sin(.48*X-.56*Z)+.64*np.sin(.53*Z+.34*X)+.58*np.cos(.83*X+.32*Z)
 if i==ORE:
  # Canal definido por la línea media del cauce y las anchuras a ambos lados de la vía.
  eje=np.array([[8194,6690.4],[8208,6691],[8214,6691.4],[8220,6694.4],[8226,6696.6],[8232,6699.1],[8238,6702.25],[8244,6705.5],[8250,6707.51],[8256,6710.96],[8263,6713.6],[8274,6714.6]])
  zc=PchipInterpolator(*eje.T)(X)
  f=Z-zc-.58*np.sin((X-8214)*.246-.5)
  A=PchipInterpolator([8194,8209,8215,8222,8232,8239,8248,8256,8265,8274],[5.3,4.35,3.73,3.94,3.37,3.45,3.25,3.1,3.84,4.83])(X)
  F=abs(f)-A+.152*sec+.33+.46*np.sin(.215*X+1.5)
  # Suavizar las cumbres secas y el pie de la pendiente visible.
  altura=l+np.clip(.252*F,-.85,.56)
  altura=np.minimum(altura,l+.59-1.6*fade((ga(D0,.56/st)-1.21)/.65))
  banda=fade((X-8204)/7)*fade((8271-X)/7)*fade((4.55-df)/2.25)*fade((5.06-D1)/2.12)
  banda*=fade((Z-6685.52)/1.93)
  banda*=fade((6722-Z)/2.2)
 else:
  zeta=ga(orig.astype(float),3.11/st)
  altura=l+np.clip((.491+.013*sec-zeta)*1.86,-.87,.42)
  altura=np.minimum(altura,l+.53-1.43*fade((ga(D0,.86/st)-1.29)/.84))
  banda=fade((21-np.hypot(X-x,Z-z))/6)*fade((4.35-df)/2.47)*fade((4.75-D1)/1.62)
  nivel=np.hypot(X-8036.4,Z-7993.6)
  mezcla=fade((8.7-np.hypot(X-8040.2,Z-7989.45))/4.3)
  nueva=l+np.clip((nivel-5.31+.048*sec)*.214,-.68,.37)
  altura=altura+mezcla*(nueva-altura)
 altura=ga(altura,.78/st if i==LAG else .46/st)
 altura=np.minimum(altura,l+.49-1.4*fade((D0-1.57)/.54))
 if i==LAG:
  altura+=.061*sec*fade((altura-l-.1)/.32)
  banda*=.9+.1*fade((.64+sec)/1.6)
 if i==ORE:
  boca=fade((4.5-abs(X-8219.55))/2.7)*fade((6693.6-Z)/1.85)
  terca=l+np.clip((6690.64+.61*(X-8219.52)-Z)*.233,-.56,.42)
  altura=altura+boca*(terca-altura)
  banda=np.maximum(banda,boca*fade((Z-6687.9)/1.5))
  altura=np.minimum(altura,l+.49-1.42*fade((ga(D0,.40/st)-1.21)/.85))
 if i==LAG:
  esquina=fade((8.45-np.hypot(X-8038.28,Z-7989.1))/3.35)
  # Transición tangente al terreno incluso donde el borde del agua corta un triángulo de la ladera.
  relieve=.164*np.logaddexp(altura/.164,t/.164)
  peso=esquina*fade((l+.54-t+.12*sec)/.43)
  altura=altura+peso*(relieve-altura)
  banda*=1-esquina*fade((t-l-.19-.072*sec)/.39)
 objetivo=s-.185+banda*(np.minimum(altura,s+2.06)-s+.185)
 top=capaY(X,Z,s,objetivo,j=3)
 print(i,len(top))
 return top
