"""Microclaros de uso, con paleta y borde distintos por oficio. Mantener intactos el relieve y la costa."""
from trazas16 import *
import suelo20 as so
from huellas20 import teselas
COLORES=[
 (105,91,69),(90,86,76),(91,79,63),(79,76,68),(85,78,67),(100,94,83),(98,86,67),(114,104,84),
 (134,119,95),(99,86,67),(110,95,72),(76,74,67),(81,73,53),(89,73,52),(102,88,68),(109,104,89)]
# Desgaste secundario de los pies y de los trabajos alrededor del acceso principal.
# Los dos últimos campos son el radio compacto y el ancho de la degradación lateral.
HUELLAS={
1:[([[-4.34,-2.36],[-1.88,-1.62],[.68,-1.82],[2.67,-1.52],[4.28,-2.38]],1.,1.22)],
2:[([[-2.23,-1.39],[-.65,-1.81],[2.02,-1.57],[2.26,.51]],.67,.88),([[-2.07,-.12],[-2.42,1.52]],.48,.72)],
3:[([[1.88,-.39],[1.27,.13],[.82,.38]],.69,.75)],
4:[([[-1.22,.11],[-1.43,1.32],[-.65,2.14],[.53,2.21]],.66,.86),([[.86,-1.8],[1.48,-1.38],[2.08,-1.13]],.69,.88)],
5:[([[-3.63,-1.14],[-2.4,-.54],[-1.8,-.25],[.92,-.13],[2.63,-.59]],.77,1.05)],
6:[([[-4.39,.36],[-3.36,.41]],.79,.85)],
7:[([[-1.34,.73],[.41,.63],[1.85,.94]],.45,.81)],
8:[([[-2.44,-1.51],[-2.62,.22],[-3.14,1.17]],.68,.97),([[1.83,-1.33],[2.66,-2.17]],.53,.81)],
9:[([[-2.22,-1.6],[.39,-1.84],[2.45,-1.65],[3.17,-.35]],.71,1.06)],
10:[([[-1.18,-.21],[-.56,.81],[.14,1.09],[1.49,.98],[2.02,.37]],.7,1.05),([[-.21,-.91],[1.64,-.83]],.84,.93)],
11:[([[3.46,.65],[4.83,1.45],[5.41,1.51]],1.24,1.26),([[-3.06,-.34],[-3.63,.65],[-3.76,1.72]],.73,1.01),([[-.77,4.21],[-.25,5.67],[.42,6.11],[.87,6.86],[1.09,7.71]],.91,1.06)],
12:[([[-3.43,-1.56],[-2.89,-.48],[-2.79,1.3]],.76,1.21),([[2.31,-.34],[3.78,-.57],[4.17,.71]],.8,.88)],
13:[([[.64,-.52],[1.25,-.11]],.43,.68)],
14:[([[.42,-.57],[1.21,-.31],[1.93,-.5]],.52,.86)],
15:[([[-.51,.64],[-.63,1.07],[.51,1.32],[2.74,.81]],.47,.96)],
16:[([[-1.51,-.66],[-2.21,.49],[-2.64,1.75],[-1.17,2.62],[.54,2.86]],.92,1.07),([[2.25,-.96],[3.31,-1.22],[4.26,-.37]],.94,.96)]}
@lru_cache(None)
def zonas():
 lista=[]
 for i,ls in PASOS.items():
  l=lugar(i);color=np.array(COLORES[i-1],float)
  for j,(w,p,b)in enumerate(ls):
   ancho=(.40 if i in (7,9,13,14,15)else .54)*w
   lista.append((l.key+'p'+str(j),l.globales(trazado(i,j)),ancho,.83 if ancho<.64 else 1.05,color))
  for j,(p,w,f)in enumerate(HUELLAS[i]):
   lista.append((l.key+'b'+str(j),sh.LineString(l.w(p)),w,f,color+[3.,3.,1.]))
 return lista
def ejecutar(destino):
 so.PAR=teselas(zonas(),so.sk.ancho)
 so.BASE=BASE;so.PARENT=MP;so.Z=T;so.previo=lambda:(None,H);so.zonas=zonas
 print('Pares',len(so.PAR),sorted(so.PAR),flush=True)
 so.preparar(destino)
 d=read(destino/'capas.json');ns=d['capas']
 assert d['antes']==MP and all(n.startswith('data/layers/')for n in ns)
 c={k[:3]for n,f in ns.items()for k in f['interior']}
 print('Cobertura efectiva',sorted(c),sum(f['pixeles']for f in ns.values()),flush=True)
if __name__=='__main__':ejecutar(T/sys.argv[1])
