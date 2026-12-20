from ensenadas import *
from arcos import optimizar
def seleccion():
 with np.load(C/'zonacosta.npz')as r:todo,zona,nivel,dc=r['sel'],r['zona'],r['agua'],r['dc']
 with np.load(C/'litoral.npz')as f:real=f['y'];g=f['agua'];wet=f['wet']
 guarda=hum|rv|campo['apoyos']|campo['navegable']|campo['tren']|campo['firme']|vigente()['respeto']|(vial<=10)|(tren<=10)
 # No acercar un plano interno al límite de su lámina ni reducir el calado de rutas transitables.
 fuera=wet&((abs(real-nivel)>.002)|(g==0))
 fuera|=(real<nivel-.01)&(h<nivel+.095)
 guarda|=ndi.maximum_filter(fuera,3)
 guarda[:2,:]=True;guarda[-2:,:]=True;guarda[:,:2]=True;guarda[:,-2:]=True
 guarda|=final()!=np.load(C/'hj.npy')
 # Congelar los encuentros comprobados desde el jugador, sin bloquear bahías enteras por cercanía a una cámara.
 for a in read(M/'fuentes/camaras.json').values():
  for k in ['feet','target']:
   if k not in a:continue
   x,_,z=a[k];i,j=celda(np.float64(x),np.float64(z));guarda[max(0,i-5):i+6,max(0,j-5):j+6]=True
 sel=(abs(dc)<21)&~guarda
 t=hidrografia()
 idx=np.flatnonzero(sel);q=nodos(idx);u,v=t.tree.query(sh.points(q),predicate='dwithin',distance=9.)
 mala=(np.max(np.abs(t.t[v,:,1]-nivel.ravel()[idx[u]][:,None]),1)>.001)
 sel.ravel()[idx[u[mala]]]=False
 return sel,todo,dc,zona,nivel,real
def prueba_litoral(k):
 inicial=final()
 sel,todo,dc,zona,nivel,real=seleccion()
 tope=np.full_like(h,.37)
 tope[campo['isla']|campo['nucleo']]=.145
 tope[todo]=.10
 tope[ndi.maximum_filter(hum,3)]=.13
 tope[abs(real-nivel)>.001]=.072
 base=inicial.copy()
 for i,cota in [(1,.75),(2,float(np.float32(1.425))),(3,float(np.float32(2.65))),(4,2.125)]:
  z=sel&(zona==i)
  m,coste=optimizar(cota,z,dc,inicial,tope)
  # Transición espacial de las correcciones y límites de la marea.
  r=np.clip(m,-tope,tope)
  r[(abs(r)<.0006)|~z]=0.
  x=(real<cota-.001)
  r[x]=np.maximum(r[x],np.minimum(0.,cota+.048-inicial[x]))
  r[(inicial==cota)]=0.
  if i==1:
   no=(inicial>1.)&(inicial+r<=1.)
   r[no]=0.
  base+=r
 activo=(base!=inicial)
 assert not np.any(activo&~sel)
 for z in [nivel,real,np.ones_like(h)]:
  assert np.all((base[activo]>z[activo])==(inicial[activo]>z[activo]))
 assert (base[activo]<nivel[activo]).sum()==(inicial[activo]<nivel[activo]).sum()
 np.save(C/(k+'.npy'),base)
 print('ajuste',activo.sum(),np.percentile(abs(base-inicial)[activo],[0,50,90,100]),flush=True)
 a=litoral_total(base);(D/(k+'_litoral.json')).write_bytes(enc(a))
if __name__=='__main__':prueba_litoral(sys.argv[1])
