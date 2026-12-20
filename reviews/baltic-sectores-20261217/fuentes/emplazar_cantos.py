from saba_cantos import *
def camara(rel=1.68,delt=(.006,.002),focal=870):
 cam=read(D/'rutaB1.json')[20]
 o=np.array(cam['feet'])+[0,rel,0]
 d=np.array(cam['target'])-o;u=unit(d);r=unit(np.cross([0,1,0],u));b=np.cross(r,u)
 u=unit(u+r*delt[0]+b*delt[1]);r=unit(np.cross([0,1,0],u));b=np.cross(r,u)
 R=np.array([r,b,u]);mid=np.array([800,450])
 def proj(pts):
  v=(pts-o)@R.T;return mid+focal*v[...,:2]/v[...,2:]
 def rayo(pts,h):
  v=R[2]+((pts-mid)/focal)@R[:2]
  return o+v*((np.broadcast_to(h,v.shape[:-1])-o[1])/v[...,1])[...,None]
 return o,R,proj,rayo
def examina():
 t,w,r=viejo();z=np.vstack([prim()[0],agua_viva(t,w,r)]);rocks=cantos(t,z,r)
 o,R,proj,rayo=camara()
 def centro(x):
  p=x[0];return np.mean(p[p[:,1]>p[:,1].max()-.065],0)
 tops=np.array([centro(v)for v in rocks]);snr=sn(tops[:,::2]);uv=proj(tops)
 for i,(l,d,pix,ht) in enumerate(zip(*snr,uv,tops[:,1])):
  if not 0<pix[0]<1490:continue
  print('%d | %.1f %+.1f %.2f '%(i,l,d,ht),*np.rint(pix).astype(int))
 print('árbol',proj([4798.35,1.46,5386.92]))
 for k,px in [('B1',[[194,454],[328,449],[490,467],[595,501],[545,555],[410,622],[255,676]]),('D1',[[468,481],[510,498],[536,515],[514,552],[453,594]])]:
  a=Plano(w if k=='B1' else z)
  v=rayo(np.array(px),.92)
  for _ in range(10):v=rayo(np.array(px),a.top(v[:,::2],.55))
  print(k,np.stack((*sn(v[:,::2]),v[:,1]),1).round(2).tolist())
if __name__=='__main__':examina()
