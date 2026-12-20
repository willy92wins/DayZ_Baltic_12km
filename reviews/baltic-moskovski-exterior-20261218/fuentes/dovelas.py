"""Sólo se descartan caras totalmente comprendidas en volumen opaco construido."""
from fabrica import *
from aligerar import interiores_ocultos
def empotradas(m,stats=False):
 if m.lod!=1:return m
 previo=collections.Counter(g for g,k,p,u in m.faces)
 # Los muros de fábrica tienen las dos caras largas explícitas y dintel
 # sólo sobre el hueco. Las testas macizas también tapan los perfiles.
 filas=[(p,fs) for g,k,p,fs in m.solids if k in ('bricks','concrete','metalplate','wood') and g.startswith(('Nave ·','Equipajes ·','Galería ·','Plaza ·','Marquesina ·'))]
 respaldo=m.macizos
 m.macizos=filas
 m=interiores_ocultos(m)
 m.macizos=respaldo
 if stats:print(previo-collections.Counter(g for g,k,p,u in m.faces))
 return m
if __name__=='__main__':
 import modelo
 from fachada import proyeccion
 for level in range(1,6):
  m=empotradas(modelo.construir(level),True)
  bad=collections.Counter()
  for g,k,p,t in m.faces:
   if k=='revoco':
    u=proyeccion(g,p)
    if abs(np.linalg.det(u[1:3]-u[0]))<0.00000000001:
     bad[g]+=1
     if bad[g]==1:print(g,p)
  print(level,bad)
