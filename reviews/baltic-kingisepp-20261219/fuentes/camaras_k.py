"""Vistas a altura de jugador. Posiciones elegidas desde el terreno y las caras del ODOL."""
from pasos_k import *
from senda_k import senda
import re
def miradores():
 a,b=KM
 return [
 (a,'La plaza del mercado',(-11.47,-16.22),(-1.3,-4.76,2.77)),
 (a,'El rótulo y el puesto de la calle',(4.12,-13.57),(0,-7,2.12)),
 (a,'Portal y salida a la ribera',(.49,-5.62),(.12,3.27,1.87)),
 (a,'Nave de hierro y lucernario',(-9.26,-.77),(2.52,.88,2.44)),
 (a,'A granel, junto a la balanza',(-8.96,-.55),(-8.13,-2.62,1.25)),
 (a,'Mostrador de lácteos y pan',(1.22,-.36),(6.47,3.8,1.37)),
 (a,'Verdura y carnicería',(.37,2.26),(-6.21,-3.15,1.42)),
 (a,'La escalera del río',(8.48,14.4),(1.6,4.2,2.49)),
 (a,'Rampa de reparto',taller(a,senda()[13]),(-10.,.52,1.73)),
 (a,'Parada, quiosco y tiendas',(-16.43,-14.47),(1.19,-24.12,1.48)),
 (a,'Camino de los talleres',taller(a,senda()[98]),(-65.3,52.,1.24)),
 (b,'Almacén desde la vía de apartado',(18.14,-17.67),(2.41,-2.68,1.88)),
 (b,'Andén y bocas de carga',(-13.71,-7.77),(-3.13,-4.95,1.64)),
 (b,'Cabrestante de la nave',(10.61,-1.34),(-4.83,1.12,1.97)),
 (b,'Palés y bultos',(-7.96,-1.61),(-.32,1.26,1.46)),
 (b,'Las bobinas de cable',(8.33,.75),(5.95,2.79,.891)),
 (b,'Oficina de expedición',(-5.38,4.76),(-9.57,6.45,1.29)),
 (b,'Entrada sur de carros',(-24.98,-3.04),(-10.68,.64,1.71)),
 (b,'Patio de mercancías',(-2.87,16.83),(-1.42,4.,1.84))]
def tomas(src,sel=None,strict=True):
 pre=read(src/'seleccion.json')
 obra=Z/pre['obra']
 v=read(obra/'obra.json')
 assert read(obra/'recorridos.json')['geometria']==v['geometria']
 if strict:
  wr=read(src/'wrp.json')
  assert code(terreno().tobytes())==wr['alturas'] and v['mundo']==wr['base']==ANT['mundo']
  assert {x['id']:x['sha']for x in read(src/'registro.json')}=={x['id']:x['sha']for x in v['nuevos']}
 d,w=pistas(obra)
 for n,t in np.load(DAT/'rail.npz').items():
  if n.endswith('_paso'):w[n]=t
  if n.endswith('_geo'):d[n]=t
 planos=[(o['ref'],sh.from_wkb(o['vis']))for o in v['plan']]
 cambio={o['id']:np.array(o['nuevo'])for o in read(obra/'verde.json')['cambios']}
 arb=[(o['id'],cambio.get(o['id'],o['raiz']),o['radio'])for o in recorte()if o['flora']]
 ar=np.array([p for i,p,r in arb]);rad=np.array([r for i,p,r in arb])
 ge=np.concatenate(list(d.values()));nom=np.repeat(list(d),[len(r)for r in d.values()])
 suelo=np.concatenate(list(w.values()))
 points=[];aux=[]
 for i,(k,tit,pos,obj)in enumerate(miradores(),1):
  n='V%02d'%i
  if sel and n not in sel:continue
  p=calle(k,pos);dest=calle(k,obj[:2]);target=[dest[0],dest[1],POSE[k][2]+obj[2]]
  ang=np.arange(0,np.pi*2,.24)
  test=np.vstack([p,p+.285*np.c_[np.sin(ang),np.cos(ang)]])
  g=cota(test);z=pisada(suelo,test);y=np.maximum(g,z)
  mm,f=vecino(ge,nom,test[:1],y[:1],1.6)
  so=float(y[0]-g[0])
  r,s=min((a.distance(Point(p)),ref)for ref,a in planos)
  aa=np.linalg.norm(ar-p,axis=1)-rad;j=int(np.argmin(aa))
  mind=min(mm[0],r,aa[j])
  print(n,np.round(pos,2),'cota',round(g[0],3),'+',round(so,3),'dH',round(np.ptp(y),3),'geo',round(mm[0],2),f[0],'P',s,round(r,2),'verde',round(aa[j],2),arb[j][0],flush=True)
  if strict:assert min(g)>1.21 and so<2.71 and np.ptp(y)<.159 and mind>.388,n
  points.append((n,tit,[p[0],y[0],p[1]],[target[0],target[2],target[1]]))
  aux.append(dict(id=n,sector=k,ground=g[0],clear=mind,support=so,local=pos,other=f[0],anterior=None))
 assert 1<=len(points)<=19 and (not sel or len(points)==len(sel))
 return points,aux
if __name__=='__main__':tomas(Z/sys.argv[1],strict=False)
