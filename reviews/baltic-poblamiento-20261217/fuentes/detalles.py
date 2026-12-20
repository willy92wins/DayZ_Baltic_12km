from ramas import *
from dataclasses import replace,asdict
import montar
# Segunda pasada a partir de la escena fotografiada con el paquete 62a53191.
DATOS=('apoyos.json','caminata.json','implantar.json','piezas.json','transito.json','trasladoB.npz','trasladoM.npz','trasladoU.npz','ramasA.json')
ORIG=TMP/'original'
def congelar():
 for n in DATOS:
  if not (ORIG/n).exists():put(ORIG/n,(D0/n).read_bytes())
 assert len(read(ORIG/'implantar.json'))==992
def conjunto_previo():
 congelar()
 return [Pieza(**k)for k in read(ORIG/'piezas.json')]
def ordenar(lista):
 o=Orden()
 o.d.clear();o.g.clear()
 for v in lista:o.insertar(v)
 return o
def cambios():
 ant=conjunto_previo()
 prev={q.ref:q for q in ant}
 editados=['M-a2','M-l10','Ba1-patiob-1','Ba1-patiob-2','B-v75','B-a11']
 m=ordenar([v for v in ant if v.ref not in editados])
 def situar(n,x,z,a=None,r=1.5,**kwargs):
  q=prev[n]
  nu=m.colocar(n,q.k,float(x),float(z),q.a if a is None else a,q.uso,radio=r,serie=q.serie,modo=q.modo,esc=q.escala,nivel=q.nivel,**kwargs)
  return nu
 # El poste encima de la entrada de la calle comercial estaba enfrentado al anterior en el mismo margen.
 situar('M-l10',8670.15,10011.4,126.,2.8)
 # Dejar una papelera junto al quiosco y aprovechar la otra para los garajes.
 situar('M-a2',8703.33,9998.85,-19.,1.4)
 m.marca('M-pl1','boxwooden',8701.4,9998.1,-47.,r=1.55)
 m.marca('M-pl2','pallet',8700.3,9997.15,-56.,r=1.6)
 # Encuadre del testero. Una masa lateral, con la entrada de la futura estación despejada.
 m.colocar('M-pl3',DIC['ab'],8754.15,10110.4,255.,uso='verde',serie='plaza',modo='origen',esc=.91,radio=2.3,mar=.65)
 m.colocar('M-pl4',DIC['ro'],8753.2,10110.1,44.,uso='verde',serie='plaza',modo='origen',esc=.92,radio=2.1,mar=.65)
 # Abrir la salida del granero. Doblar el paño en el costado del jardín en vez de eliminarlo.
 l0=prev['Ba1-patiob-2'];l=situar('Ba1-patiob-2',*l0.rel(1.38,0.),r=0.);p=l.rel(-l.w/2,0.)
 az=l.a-90.
 vec=p+ejes(az)[0]*(prev['Ba1-patiob-1'].w*.5)
 situar('Ba1-patiob-1',*vec,az,0.)
 situar('B-v75',5582.75,8072.1,r=1.4)
 situar('B-a11',5561.25,8097.0,r=2.)
 print('pendientes',m.omitidas)
 for q in m.lista():
  if q.ref in editados or q.ref not in prev: print(q.ref,q.p.round(2),round(q.a,1))
 assert not m.omitidas
 # Paquetes de tabla bajo cubierta. El volumen convexo general incluiría todo el aire interior.
 nave=m['Ps2'];pila=[]
 for j,(k,x,z,a)in enumerate([('boardspack1',-3.13,-5.55,0.),('pallets2',-3.09,-2.72,-7.),('boxwooden',-3.11,-7.95,-4.),
                               ('boardspack2',3.04,3.54,0.),('boardspack1',3.12,7.02,1.),('pallet',-3.07,5.9,13.)]):
  p=nave.rel(x,z)
  obj=Pieza('P-int'+str(j),'misc_'+k,*p,nave.a+a,'detalle','cubierta')
  assert nave.huella.contains(obj.huella)
  assert all(obj.huella.distance(o.huella)>.18 for o in pila)
  assert not any(v.intersects(obj.huella)for v in nave.pasillos)
  m.insertar(obj);pila.append(obj)
 return [m[v.ref]for v in ant]+[v for v in m.lista()if v.ref not in prev]
def criterio(nueva):
 for q in nueva:
  if q.ref=='Bs2':
   for lado in (-1,1):
    a=rect(q.rel(-.1,lado*13.85),q.a,3.8,7.5)
    print('granero',lado,[(v.ref,round(a.distance(v.huella),3))for v in nueva if v.loc=='B'and v!=q and a.distance(v.huella)<.34])
  if q.ref=='Ps2':
   for x,z,w,d in [(0,0,4.15,28.),(0,0,13.,2.7),(0,10.05,13.,1.78),(0,-10.,13.,1.78)]:
    a=rect(q.rel(x,z),q.a,w,d)
    print('cubierta',z,[(v.ref,round(a.distance(v.huella),3))for v in nueva if v.loc=='P'and v!=q and a.distance(v.huella)<.04])
if __name__=='__main__':criterio(cambios())
