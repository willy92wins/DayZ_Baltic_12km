from control_s import *
# Plano analítico independiente del cliente. Alturas milimétricas relativas al cero de cada panel.
def curvas(box):
 poner()
 cat={int(i):r for i,r in read(box/'grupo.json').items()};out=box/'forma';out.mkdir(exist_ok=True)
 areas=[('Tigoda · El recodo',[11450.85,6820],(42.,30.),1.69921875,[16828130]+vat+[19395341]),('Tigoda · La entrada',[11407.3,6770.4],(22.4,16.),1.69921875,[19399098,16828130]+vat[:6]),('Orédezh · El rápido',[7506.82,6644.9],(19.6,14.),8.25,list(range(16820623,16820634))),('Arroyo 113 · La poza',[3470.94,3035.84],(21.,15.),1.943,[16830418,16830419])]
 grid2={}
 for ix,(title,center,(w,h),base_y,ids)in enumerate(areas):
  x,z=center
  px,pz=np.meshgrid(np.linspace(x-w/2,x+w/2,602),np.linspace(z+h/2,z-h/2,430))
  q=np.c_[px.ravel(),pz.ravel()]
  for num,T in enumerate((G0,G)):
   if not num or ix in (0,2):
    orig=D/'paisaje/forma';name=str(ix)+str(num)
    grid2[name]=read(orig/'perfiles.json')[name]
    dest=out/(name+'.npz')
    if not dest.exists():dest.hardlink_to(orig/dest.name)
    continue
   aux=[objnew(i,cat[i]) if num and i in cat else obR(i) for i in ids]
   v=lamina(multi(aux,'vista'),q)
   b=np.maximum.reduce([suelo(T,*q.T),lamina(multi(aux,'gravaV'),q),lamina(multi(aux,'grava'),q)])
   d=v-b
   wet=d>.001
   h0=np.maximum(v,b)-base_y
   name=str(ix)+str(num)
   np.savez(out/(name+'.npz'),alt=h0.reshape(px.shape),p=np.maximum(0,d).reshape(px.shape))
   grid2[name]=dict(title=title,center=center,width=w,step=w/601,level=base_y)
   l,_=label(wet.reshape(px.shape))
   nums=sorted(np.bincount(l.ravel())[1:].tolist(),reverse=True)
   print(name,nums[:12],flush=True);assert len([n for n in nums if n>=8])==1
 save(out/'perfiles.json',grid2)
if __name__=='__main__':curvas(D/sys.argv[1])
