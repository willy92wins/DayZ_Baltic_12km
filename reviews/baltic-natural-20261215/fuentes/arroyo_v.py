from corriente import *
from ribazos_v import prado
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
 # Enterrar la línea de grava alta en el suelo de la curva. Las dos lenguas
 # de arrastre continúan hacia el agua en diagonal y se cierran dentro del lecho.
 mix=fade((z-3033.)/1.94)*fade((3042.4-z)/1.93)*fade((x-3465.87)/.54)*fade((3467.61-x)/.62)
 cresta=2.017-.245*(x-3466.47)+.014*np.cos(2.56*z-.82*x)
 frente=1.971+.009*np.sin(1.33*z)
 tope=np.maximum(cresta,frente-.24*np.maximum(0,d-.5))
 adj=np.minimum(y+delta,tope)
 for cx,cz,largo,ancho,giro,alto in [(3466.71,3037.28,.74,.56,-.56,.127),(3466.78,3040.32,.82,.59,.65,.153),(3467.29,3035.04,.45,.69,-.22,.136)]:
  u=x-cx;v=z-cz
  rad=((u*np.cos(giro)+v*np.sin(giro))/largo)**2+((v*np.cos(giro)-u*np.sin(giro))/ancho)**2
  adj+=alto*np.exp(-rad)
 delta+=mix*(adj-y-delta)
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
 spots.extend([(3466.79,3037.19,.291,.153,.46,.115),(3467.03,3037.04,.16,.11,1.1,.078),
               (3466.89,3037.59,.091,.143,-.63,.068),(3466.66,3040.18,.37,.229,1.2,.121),
               (3466.83,3040.51,.165,.211,.12,.064)])
 rocas=cantos(m,p,wt,spots,116739,g2)
 rng=np.random.default_rng(116740)
 pools=[]
 for xx,zz,r,ds,count in [(3466.76,3038.1,.22,.73,36),(3467.2,3035.49,.37,.62,48),(3468.95,3032.28,.6,.54,39),(3470.13,3036.73,.42,.85,57),(3471.4,3034.89,.38,.38,26),(3472.73,3033.17,.54,.74,55),(3472.46,3028.84,.66,.63,48),(3476.86,3030.13,.37,.78,38),(3469.96,3039.91,.21,.62,43)]:
  pools.append(rng.normal([xx,zz],[r,ds],(count,2)))
 for xx,zz,r,ds,count in [(3466.3,3037.15,.22,.59,22),(3466.35,3040.17,.23,.49,20),(3466.86,3035.51,.17,.37,11)]:
  pools.append(rng.normal([xx,zz],[r,ds],(count,2)))
 q=np.vstack(pools);u=suelo1(q);f=np.maximum(u,lamina(g2,q))
 ok=(f>1.977)&(f<2.34)&(f>lamina(rocas,q))&(sh.distance(lado,sh.points(q))<1.12)
 n=prado(h,p,np.c_[q[:,0],f,q[:,1]][ok],i,.625)
 rematar(m,i)
 preparo(root)
 out=nmodelo(root,i,m,cauce='Arroyo 113',cantos=len(spots),matas=n)
 print('orilla',n,len(spots),np.min(delta),np.max(delta))
 finish(root,{i:out})
if __name__=='__main__':naturalizar(D/sys.argv[1])
