from gargantaR import *
def leg(d,origin,A,B,s):
 Q=np.array(origin)+s[:,None,None]*np.array(A)[None,None,:]+np.linspace(-5.,5.,201)[None,:,None]*np.array(B)
 U,V,T,W,J=[eval2(d,d[k],Q[:,:,0],Q[:,:,1])for k in ('u','h','t','w','j')]
 def blend(K):
  a=d[K];x=eval2(d,np.where(a>0,a,0),Q[:,:,0],Q[:,:,1])
  w=eval2(d,(a>0).astype(float),Q[:,:,0],Q[:,:,1])
  return np.where(w>.5,x/np.maximum(w,.001),-99.)
 W=blend('w');U=blend('u')
 for a,top,t,w,j,u in zip(s,V,T,W,J,U):
  wet=w>top+.008;real=u>j+.008
  if not wet.any():continue
  i,k=np.flatnonzero(wet)[[0,-1]]
  p=t-top
  idx=np.arange(i-20,k+26,5).clip(0,200)
  q=['%+.2f'%(top[b]-np.max(w[wet]))for b in idx]
  print(f'{a:.1f} {i*.05-5:+.2f} {k*.05-5:+.2f}',f'{wet.sum()*.05:.2f} {real.sum()*.05:.2f}',*q[:22])
def test0():
 d=zonaR('KR',.042,36.)
 x,z=5879.8,1235.6
 leg(d,[x,z],np.array([.7071,-.7071]),np.array([.7071,.7071]),np.arange(-6.,6.1,1.))
 box=tab[np.hypot(tab['matrix'][:,9]-x,tab['matrix'][:,11]-z)<18]
 print([(int(i['ids']),Path(names[i['model']]).name)for i in box if not names[i['model']].startswith(namespaces)])
 print([(int(i['ids']),Path(names[i['model']]).name)for i in box if names[i['model']].startswith(namespaces)])
 print('wet',hum()[np.hypot(*(hum()-[x,z]).T)<25])
if __name__=='__main__':cambiar(bajo);test0()
