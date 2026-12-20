from sBMapa import *
def grupos(n,path):
 js=nuevos[n]+orillas[n]
 return {i:fnmb(n,path)(i)for i in js}
def surcos(n,path):
 cambios()
 c,L,y,r=ruta(n);x1,x2,z1,z2=dom[n];st=.07
 part=grupos(n,path)
 X,Z=np.meshgrid(np.arange(x1,x2,st),np.arange(z1,z2,st))
 Q=np.c_[X.ravel(),Z.ravel()]
 l,s,u,rad,b,ex=local(n,Q)
 FG=np.maximum(alturas(X,Z),calc(np.vstack([residual(n,0),*[p[0]for p in part.values()]]),Q).reshape(X.shape))
 W=calc(np.vstack([residual(n,1),*[p[1]for p in part.values()]]),Q).reshape(X.shape)
 D=edt(FG>=W)*st
 H=FG.ravel()
 A=(l>0.1)&(l<L-.1)&(abs(u)<rad+4.)
 b=abs(u)-rad>.4
 g=np.hypot(*np.gradient(FG,st)).ravel()
 jump=abs(FG-ndi.gaussian_filter(FG,.175/st)).ravel()
 print(n,'max paso',np.round(np.max(g[A]),2),'P98',np.round(np.percentile(g[A],98),3))
 for name,arr,ms in [('pendiente',g,A),('hueco',jump,A&b),('bajo terreno',(y(s)-H),A&(D.ravel()>.56))]:
  used=[]
  for j in np.argsort(-np.where(ms,arr,-1.)):
   if used and np.min(lens(Q[used]-Q[j]))<2.:continue
   used.append(j)
   if len(used)==5:break
  print(name,np.c_[arr[used],Q[used],H[used],(W.ravel())[used],D.ravel()[used]].round(2).tolist())
 if n=='Z':
  t=np.vstack([p[0]for p in part.values()])
  p=defend(1409.,1126.,25.5)
  gu=sh.intersects(p,sh.polygons(t[:,:,::2]))
  print('sobre zona sensible',gu.sum(),'tamaño',np.sum(sh.area(sh.intersection(sh.polygons(t[gu][:,:,::2]),p))))
  if gu.any():print(t[gu].min((0,1)),t[gu].max((0,1)))
if __name__=='__main__':
 for n in sys.argv[2:]:surcos(n,sys.argv[1])
