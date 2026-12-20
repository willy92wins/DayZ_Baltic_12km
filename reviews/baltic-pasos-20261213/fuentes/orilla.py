from repaso import *
shoulder={
'SU':[(7584,{8388:4.19,8394:3.98,8400:3.76,8406:3.97,8412:3.72,8418:4.98}),(7572,{8394:4.33,8400:4.28,8406:3.90,8412:3.72,8418:3.55}),(7578,{8418:3.97}),(7566,{8406:4.19,8412:4.17,8418:4.09}),(7560,{8448:4.41,8454:4.08,8460:4.08,8466:4.23}),(7554,{8460:3.76,8466:4.08}),(7548,{8466:3.73}),(7542,{8454:4.02,8460:3.69})],
'SA':[(4506,{5976:3.78,5982:3.77}),(4500,{5970:3.77,5976:3.69,5982:3.68,5988:3.73,5994:3.72,6000:3.79}),(4494,{5976:3.55,5988:3.62,5994:3.64,6000:3.76})],
'Z1':[(1170,{1416:3.425,1422:3.23,1428:3.13,1434:3.16}),(1164,{1410:3.45,1416:3.32,1422:3.01}),(1158,{1410:3.535,1416:3.33,1422:2.962}),(1152,{1410:3.675,1416:3.61})]}
def terminal(k):
 h=grid.copy()
 for z,p in shoulder[k]:
  for x,y in p.items():
   pos=where(x,z)
   if freeze[pos]:continue
   h[pos]=min(grid[pos],y)
 c,v,b=data(k);lim=blocked(win[k]);x,z,r=win[k]
 a=(grid.astype('f8')-h).ravel()
 def bound(p,f):
  st,wt=stencil(p)
  cap=np.maximum(0,suelo(grid,*p.T)-f)
  for n in np.flatnonzero((a[st]*wt).sum(1)>cap):
   i=st[n];d=np.dot(a[i],wt[n])
   if d>cap[n]:a[i]*=max(0.,cap[n]-1.e-5)/d
 rr=near(wood,x,z,r)[:,::2]
 bound(rr,np.maximum(heights(c,rr),heights(v,rr))+.082)
 for t in (c,v):
  l=boundary(t).boundary
  q=samples(l,.08);y=heights(t,q)
  bound(q,np.where(heights(b,q)<y,y+.065,-80))
  w=wet(t,grid,b,win[k])
  q=samples(w.boundary.intersection(lim.buffer(.01)),.1);bound(q,heights(t,q)+.002)
 if len(b):
  q=samples(boundary(b).boundary,.1);y=heights(b,q);bound(q,np.where(y<=suelo(grid,*q.T)+.001,y+.05,-80))
 return (grid-a.reshape(grid.shape)).astype(grid.dtype)
def testend(k):
 h=terminal(k);np.save(P/(k+'final.npy'),h)
 c,v,b=data(k);x,z,r=win[k]
 lock=blocked(win[k]);testsafe(k,h,(c,v,b))
 print(k,'nodos',np.sum(h!=grid),np.max(abs(h-grid)))
 for t in (c,v):
  w=wet(t,h,b,win[k]);w0=wet(t,grid,b,win[k])
  a,e=sides(w,k)
  print('  cambio',round(w.symmetric_difference(w0).intersection(lock).area,8),'nuevo',round(w.difference(w0).area,4),'perdido',round(w0.difference(w).area,3),'gap',round(a.distance(e),3))
 dx,dz,r={'SA':(5988,4482,56),'Z1':(1428,1158,39),'SU':(8430,7566,52)}[k]
 sheet=Image.new('RGB',(800,400))
 for i,g in enumerate([grid,h]):
  sheet.paste(vista_web(dbs[1],g,(dx,dz,r),400),(400*i,0))
 sheet.save(P/(k+'perfil.png'))
if __name__=='__main__':
 for k in shoulder:testend(k)
