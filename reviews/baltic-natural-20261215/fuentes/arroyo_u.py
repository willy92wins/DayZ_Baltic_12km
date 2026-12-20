from corriente import *
def naturalizar(root):
 i=16830419;p=ubicR(i);m=mR(i);h,g,me,rd=m.lods
 recortar(h);a=points(h)[:529]+p
 assert np.max(abs(a-(points(rd)[:529]+p)))<.00001
 x,y,z=a.T
 base=suelo1(a[:,::2]);wt=laminar(h,p,'flowmap')
 # Suavizar la arruga exterior donde puede cubrirla el suelo. Dentro, alternar
 # lenguas convexas de arena y bordes rasos sin destapar el extremo del agua.
 lado=poly(wt);d=sh.distance(sh.points(a[:,::2]),lado.boundary)
 d=np.where(sh.intersects(lado,sh.points(a[:,::2])),d,-d)
 w=fade((z-3026.8)/1.52)*fade((3044.4-z)/2.6)
 factor=fade((base-1.955)/.115)*fade((.51-d)/.63)
 borde=y-np.maximum(y-base+.044,0)*factor*w
 mic=.022*np.sin(.8*x+.69*z)+.034*np.sin(1.59*x-.68*z)+.026*np.cos(1.93*z+.35*x)
 bancos=0*mic
 for cx,cz,r,dz,a1 in [(3467.15,3036.,.65,1.3,.092),(3467.04,3039.2,.53,.73,.11),(3469.75,3036.45,.75,1.2,.103),(3472.4,3033.5,.57,1.1,.111),(3472.95,3029.,.83,.62,.066),(3476.48,3029.85,.78,.85,.091)]:
  bancos+=a1*np.exp(-((x-cx)/r)**2-((z-cz)/dz)**2)
 delta=borde-y+w*(mic*fade((d+.93)/.8)*fade((1.17-d)/1.)+bancos)
 delta=np.maximum(delta,np.where((abs(d)<.48)&(base<1.967),0,-2.))
 # Enterrar el rebose lateral de la lámina visual sobre el banco este.
 orla=fade((x-3469.49)/.29)*fade((3471.59-x)/.75)*fade((z-3036.95)/.64)*fade((3040.41-z)/.79)
 delta+=orla*np.maximum(2.013+.018*np.sin(1.71*z)-y-delta,0)
 for lod in (h,rd):
  for j,dy in enumerate(delta):lod.points[j].coords=tuple(a[j]+[0,dy,0]-p)
  normales(lod,[f for f in lod.faces if 'gravel'in f.texture])
 g2=laminar(rd,p,'gravel')
 fisico(m,g2,p)
 spots=[(3467.18,3038.94,.39,.21,1.12,.105),(3467.36,3038.64,.18,.11,-.65,.061),
 (3467.08,3039.31,.21,.168,.52,.085),(3467.21,3035.6,.295,.185,-.91,.121),(3467.3,3035.88,.18,.12,-.89,.089),
 (3469.92,3036.78,.41,.26,.95,.18),(3469.83,3036.37,.28,.19,-.48,.085),
 (3470.32,3036.41,.2,.17,.97,.105),(3469.61,3036.92,.17,.11,.08,.063),
 (3472.64,3033.86,.42,.25,-.6,.161),(3472.33,3034.03,.22,.141,.32,.089),
 (3472.59,3029.26,.36,.19,.53,.127),(3473.,3028.81,.23,.14,1.1,.08)]
 rocas=cantos(m,p,wt,spots,116739,g2)
 rng=np.random.default_rng(116740)
 pools=[]
 for xx,zz,r,ds,count in [(3466.76,3038.1,.22,.73,36),(3467.2,3035.49,.37,.62,48),(3468.95,3032.28,.6,.54,39),(3470.13,3036.73,.42,.85,57),(3471.4,3034.89,.38,.38,26),(3472.73,3033.17,.54,.74,55),(3472.46,3028.84,.66,.63,48),(3476.86,3030.13,.37,.78,38),(3469.96,3039.91,.21,.62,43)]:
  pools.append(rng.normal([xx,zz],[r,ds],(count,2)))
 q=np.vstack(pools);u=suelo1(q);f=np.maximum(u,lamina(g2,q))
 ok=(f>1.977)&(f<2.34)&(f>lamina(rocas,q))&(sh.distance(lado,sh.points(q))<1.12)
 n=prado(h,p,np.c_[q[:,0],f,q[:,1]][ok],i,.55)
 rematar(m,i)
 preparo(root)
 out=nmodelo(root,i,m,cauce='Arroyo 113',cantos=len(spots),matas=n)
 print('orilla',n,len(spots),np.min(delta),np.max(delta))
 finish(root,{i:out})
if __name__=='__main__':naturalizar(D/sys.argv[1])
