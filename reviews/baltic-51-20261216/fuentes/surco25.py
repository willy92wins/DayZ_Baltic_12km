from talud25b import *
def prior(i):
 if i in c25:
  with np.load(D/'N25'/(str(i)+'.npz'))as f:return [f[k]for k in f.files]
 return nueva(i)
def mark(v):
 x,z=v['x'],v['z'];h=v['h'];w=v['w'];st=v['step']
 wet=w>h+.008
 shore=ndi.distance_transform_edt(~wet)*st
 sel=(shore<4.2)&(shore>.01)&(x>12165)&(x<12218)
 slope=np.hypot(*np.gradient(h,st))
 local=ndi.grey_dilation(slope,size=(19,19))
 peaks=np.argwhere((slope==local)&(slope>.65)&sel)
 peaks=sorted(peaks.tolist(),key=lambda x:-slope[tuple(x)])[:8]
 print('extremos',[(round(float(x[tuple(a)]),2),round(float(z[tuple(a)]),2),round(float(slope[tuple(a)]),2),int(v['owner'][0][tuple(a)]))for a in peaks])
 return np.stack((h,w))
def exam():
 aplicar()
 for get in (nueva,prior):
  a=scene(12195,8157,70,900,get,add=[*c25,16828857]);mark(a)
  c,L,r=series();s=np.array([9.,22.,37.,44.,49.,51.,56.,59.,63.])
  p,b=line(c,L,r,s);N=cv(un(c(s,1)))
  u=np.arange(-6.,6.1,.07)
  q=p[:,None,:]+N[:,None,:]*u[None,:,None]
  g=np.vstack([get(i)[0]for i in [*c25,16828857,16828843]])
  F=alturas(q[:,:,0],q[:,:,1])
  h=np.maximum(calc(g,q),F)
  crest=[]
  for j,t in enumerate(s):
   dy=[]
   for sign in (-1,1):
    m=np.argsort(u*sign);m=m[u[m]*sign>b[j]+.05]
    v=h[j,m];dr=v-np.minimum.accumulate(v[::-1])[::-1];dy.append(round(float(dr.max()),3))
   crest.append(dy)
   if t in [37.,51.]:print(t,np.round(h[j,::9],2))
  print('crestas',crest)
if __name__=='__main__':exam()
