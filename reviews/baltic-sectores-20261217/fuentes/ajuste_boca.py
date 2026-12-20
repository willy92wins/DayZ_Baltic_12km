from boca_revision import *
def comparar(g,tr,t):
 step=.064;x=4799.;z=5376.
 xx=np.arange(x,4824.,step);zz=np.arange(z,5352.,-step)
 q=np.stack(np.meshgrid(xx,zz),-1).reshape(-1,2)
 sola=suelo(q,t);arena=Plano(g).top(q);agua=Plano(tr).top(q,0.75);y=np.maximum(sola,arena)
 sup=[l for l in costa((agua-y).reshape(len(zz),len(xx)),x,z,step) if len(l)>45]
 top=[]
 for l in sup:
  if cum(l)[-1]<3.:continue
  p=equi(l,.125);ab=unit(p[8:]-p[:-8])
  giro=np.rad2deg(np.arccos(np.clip(np.sum(ab[:-8]*ab[8:],1),-1.,1.)))
  top+=list(zip(giro,p[8:-8]))
 top.sort(key=lambda t:-t[0]);ls=[]
 for d,p in top:
  if any(leng(r-p)<1.9 for r in ls):continue
  ls.append(p)
  if len(ls)==8:break
  q2=p[None];m=diseño(q2)
  print(round(float(d),1),p.round(2),np.round([suelo(q2,t)[0],Plano(g).top(q2)[0],m[0][0],m[1][0]],3),flush=True)
if __name__=='__main__':
 t=molde();comparar(grava(t),np.vstack([superficie(),prim()[0]]),t)
